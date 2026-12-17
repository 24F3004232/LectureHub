# Run from the folder that has your template:
#     python update_dashboard.py dashboard.html
import sys

path = sys.argv[1]
original = open(path, encoding='utf-8').read()
s = original

titles = ['Square subject tabs', 'Subject info', 'Notes (desktop', 'MOBILE CARD LIST', 'TAB SWITCHING', 'YOUTUBE LINK']

def find(text, marker, begin):
    pos = text.index(marker, begin)
    if marker in titles:
        pos = text.rindex('/*', 0, pos)
    return pos

def cut(text, start, end, new):
    a = find(text, start, 0)
    b = find(text, end, a + 3)
    return text[:a] + new + text[b:]

new_css = '''/* ── Date tiles ───────────────────────────────── */
.date-section { margin-bottom: 28px; }
.date-section > summary {
  cursor: pointer;
  font-size: 16px;
  font-weight: 700;
  color: var(--text);
  margin-bottom: 12px;
}
.date-tile {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  box-shadow: var(--shadow-1);
  margin-bottom: 14px;
}
.date-section.recent .date-tile { border-color: var(--accent); }
.date-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 12px;
  padding: 12px 16px;
  background: var(--surface2);
  border-radius: var(--radius) var(--radius) 0 0;
}
.date-head h3 { margin: 0; font-size: 15px; color: var(--text); }
.date-head span { font-size: 12px; color: var(--muted); }
.ev-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto auto;
  align-items: center;
  gap: 8px 16px;
  padding: 14px 16px;
  border-top: 1px solid var(--border-dim);
}
.ev-row.watched-row { opacity: .6; }
.ev-meta { font-size: 12px; color: var(--muted); margin-bottom: 4px; }
.ev-subject { color: var(--violet-ink); font-weight: 700; margin-right: 8px; }
.ev-row .desc-display { grid-column: 1 / -1; grid-row: 2; height: auto; max-height: 64px; padding: 0; }
.manage { margin-top: 32px; color: var(--muted); }
.manage summary { cursor: pointer; font-weight: 600; }
.manage-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  padding: 12px 0;
  border-bottom: 1px solid var(--border-dim);
  font-size: 13px;
}
.manage-row strong { display: block; color: var(--text); }
.manage-row form { margin: 0; }

'''

responsive = '''/* ── Responsive ───────────────────────────────── */
@media (max-width: 800px) {
  .dash-title { font-size: 20px; }
  .ev-row { grid-template-columns: minmax(0, 1fr) auto; }
  .ev-main { grid-column: 1; grid-row: 1; }
  .ev-row .watch-btn { grid-column: 2; grid-row: 1; width: 44px; height: 44px; }
  .ev-link { grid-column: 1 / -1; grid-row: 2; }
  .ev-row .desc-display { grid-row: 3; }
  .yt-input-wrap input[type="url"] { flex: 1; width: auto; }
}
'''

# CSS: drop tab, subject card, table and mobile card styles
s = cut(s, 'Square subject tabs', '.tab-btn {', '')
s = cut(s, 'Subject info', '.cal-title {', new_css)
s = cut(s, 'Notes (desktop', '.desc-display {', '')
s = cut(s, 'MOBILE CARD LIST', '{% endblock %}\n\n{% block content %}', responsive)

content = '''<div class="dashboard-toolbar">
  <button class="tab-btn sync-btn" onclick="syncAll(this)" title="Sync all subjects">
    <span class="tab-name"><span class="sync-icon">↻</span> Sync</span>
    <span class="tab-count"></span>
  </button>
</div>

{# Group the events of all subjects by date #}
{% set days = {} %}
{% for subj in subjects %}
  {% for ev in events_by_subject[subj.id] %}
    {% if ev.date %}
      {% set key = ev.date.strftime('%Y-%m-%d') %}
      {% set time_key = ev.date.strftime('%H:%M') %}
    {% else %}
      {% set key = '' %}
      {% set time_key = '' %}
    {% endif %}
    {% set _ = days.setdefault(key, []) %}
    {% set _ = days[key].append((time_key, ev.id, subj.name, ev)) %}
  {% endfor %}
{% endfor %}

{% set today = now.strftime('%Y-%m-%d') %}
{% set past = [] %}
{% set upcoming = [] %}
{% set undated = [] %}
{% for key in days.keys()|sort %}
  {% if key == '' %}
    {% set _ = undated.append(key) %}
  {% elif key > today %}
    {% set _ = upcoming.append(key) %}
  {% else %}
    {% set _ = past.insert(0, key) %}
  {% endif %}
{% endfor %}

{% for heading, keys in [('Recent', past[:2]), ('Upcoming', upcoming), ('Earlier', past[2:] + undated)] %}
{% if keys %}
<details class="date-section {{ heading|lower }}" {% if heading != 'Upcoming' %}open{% endif %}>
  <summary>{{ heading }}</summary>

  {% for key in keys %}
  <section class="date-tile">
    <div class="date-head">
      {% if key %}
        <h3>{{ days[key][0][3].date.strftime('%a, %d %b %Y') }}</h3>
      {% else %}
        <h3>No date</h3>
      {% endif %}
      <span>Events: {{ days[key]|length }}</span>
    </div>

    {% for sort_time, ev_id, subject_name, ev in days[key]|sort %}
    <div class="ev-row {% if ev.watched %}watched-row{% endif %}" id="row-{{ ev.id }}">
      <div class="ev-main">
        <div class="ev-meta">
          <span class="ev-subject">{{ subject_name }}</span>
          {% if ev.date %}{{ ev.date.strftime('%I:%M %p') }} IST{% endif %}
        </div>
        <a class="cal-title" href="{{ url_for('main.event_detail', event_id=ev.id) }}">
          <span class="play-icon">▶</span> {{ ev.calendar_title }}
        </a>
      </div>

      <div class="ev-link">
        {% if ev.drive_link %}
          <a class="link-badge link-drive" href="{{ url_for('main.event_detail', event_id=ev.id) }}">🎬 Recording</a>
        {% elif ev.meet_link and (not ev.end_datetime or now < ev.end_datetime) %}
          <a class="link-badge link-meet" href="{{ ev.meet_link }}" target="_blank" rel="noopener">📹 Join Live</a>
        {% elif ev.youtube_link %}
          <a class="link-badge link-yt" href="{{ url_for('main.event_detail', event_id=ev.id) }}">▶ YouTube</a>
          <button type="button" class="link-edit-btn" onclick="showYtInput('{{ ev.id }}', true)" title="Edit YouTube link">✏</button>
          <div class="yt-input-wrap" id="yt-wrap-{{ ev.id }}" style="display:none;">
            <input type="url" id="yt-url-{{ ev.id }}" value="{{ ev.youtube_link }}">
            <button type="button" class="yt-save-btn" onclick="saveYt('{{ ev.id }}')">Save</button>
            <button type="button" class="yt-cancel-btn" onclick="hideYtInput('{{ ev.id }}')">Cancel</button>
          </div>
        {% else %}
          <div class="yt-input-wrap" id="yt-wrap-{{ ev.id }}">
            <input type="url" id="yt-url-{{ ev.id }}" placeholder="Paste YouTube link…" autocomplete="off">
            <button type="button" class="yt-save-btn" onclick="saveYt('{{ ev.id }}')">Save</button>
          </div>
        {% endif %}
      </div>

      <button class="watch-btn {% if ev.watched %}done{% endif %}" id="watch-{{ ev.id }}"
              onclick="toggleWatch({{ ev.id }})"
              title="{% if ev.watched %}Mark as unwatched{% else %}Mark as watched{% endif %}">
        {% if ev.watched %}✓{% else %}○{% endif %}
      </button>

      {% if ev.user_description %}
      <div class="desc-display" data-md="{{ ev.user_description }}">
        <div class="markdown-preview"></div>
      </div>
      {% endif %}
    </div>
    {% endfor %}
  </section>
  {% endfor %}
</details>
{% endif %}
{% endfor %}

{% if not days %}
<div class="empty-state">
  <div class="icon">📅</div>
  <h3>No events yet</h3>
  <p>Hit <strong>Sync</strong> above to fetch events from your calendars.</p>
</div>
{% endif %}

{% if subjects %}
<details class="manage">
  <summary>Manage subjects</summary>
  {% for subj in subjects %}
  {% set evs = events_by_subject[subj.id] %}
  <div class="manage-row">
    <div>
      <strong>{{ subj.name }}</strong>
      Watched {{ evs|selectattr('watched')|list|length }} of {{ evs|length }}.
      {% if subj.filter_start or subj.filter_end %}
        Period: {% if subj.filter_start %}{{ subj.filter_start.strftime('%d %b %Y') }}{% else %}start{% endif %}
        to {% if subj.filter_end %}{{ subj.filter_end.strftime('%d %b %Y') }}{% else %}now{% endif %}
      {% endif %}
    </div>
    <form action="{{ url_for('main.delete_subject', subject_id=subj.id) }}" method="POST"
          onsubmit="return confirm('Remove {{ subj.name }}? All events will be deleted.')">
      <button class="btn btn-danger" type="submit">Delete Subject</button>
    </form>
  </div>
  {% endfor %}
</details>
{% endif %}

'''
s = cut(s, '<!-- TOOLBAR', '{% endblock %}\n\n{% block scripts %}', content)

# JS: tabs no longer exist
s = cut(s, 'TAB SWITCHING', 'YOUTUBE LINK', '')
s = cut(s, "  const subjectTabs =", "  btn.disabled = true;", "  const subjects = {{ subjects|map(attribute='name')|list|tojson }};\n\n")
open(path + '.bak', 'w', encoding='utf-8').write(original)
open(path, 'w', encoding='utf-8').write(s)
print('Updated ' + path + '. Old copy saved as ' + path + '.bak')