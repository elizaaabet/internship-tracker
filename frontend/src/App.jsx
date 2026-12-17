import { useEffect, useState } from "react";
import { api } from "./services/api";
import { deadlineInfo, getDeadlines, getPlannedInterviews, groupApplications } from "./planning.mjs";

const statuses = {
  saved: "Сохранено",
  applied: "Отклик отправлен",
  hr_screening: "HR-скрининг",
  interview: "Собеседование",
  offer: "Оффер",
  rejected: "Отказ",
  withdrawn: "Отозвано"
};

const stages = {
  hr: "HR-интервью",
  technical: "Техническое интервью",
  final: "Финальное интервью",
  other: "Другое"
};

const outcomes = {
  planned: "Запланировано",
  passed: "Пройдено",
  failed: "Не пройдено",
  cancelled: "Отменено"
};

const priorities = { low: "Низкий", medium: "Средний", high: "Высокий" };
const pages = ["Dashboard", "Вакансии", "Планер", "Аналитика", "Компании", "Собеседования"];

function formatDate(value) {
  return value ? new Date(value).toLocaleString("ru-RU") : "—";
}

function formatSalary(item) {
  const { salary_min, salary_max, currency } = item;
  if (salary_min == null && salary_max == null) return "Не указана";
  if (salary_min == null) return `До ${salary_max} ${currency}`;
  if (salary_max == null) return `От ${salary_min} ${currency}`;
  return `${salary_min.toLocaleString("ru-RU")} – ${salary_max.toLocaleString("ru-RU")} ${currency}`;
}

async function loadData() {
  const [companies, applications, interviews, statistics, analytics] = await Promise.all([
    api.getCompanies(),
    api.getApplications(),
    api.getInterviews(),
    api.getStatistics(),
    api.getAnalytics()
  ]);
  return { companies, applications, interviews, statistics, analytics };
}

function FavoriteButton({ item, onToggle, busy }) {
  const title = item.is_favorite ? "Убрать из избранного" : "Добавить в избранное";
  return <button type="button" className={`favorite-button ${item.is_favorite ? "is-favorite" : ""}`}
    aria-label={`${title}: ${item.title}`} title={title} aria-pressed={Boolean(item.is_favorite)}
    disabled={busy} onClick={() => onToggle(item)}>{item.is_favorite ? "★" : "☆"}</button>;
}

function PriorityBadge({ value }) {
  return <span className={`priority-badge ${value || "medium"}`}>{priorities[value] || priorities.medium}</span>;
}

function AnalyticsPanel({ analytics }) {
  if (!analytics?.funnel) return <section className="panel"><p>Загрузка аналитики…</p></section>;
  const funnel = analytics.funnel;
  const percent = value => value == null ? "—" : `${value.toLocaleString("ru-RU")}%`;
  const maxCount = Math.max(1, ...analytics.weekly_applications.map(item => item.count));
  return <>
    <div className="stats analytics-stats">
      {[
        ["Подтверждённые отклики", funnel.applied],
        ["Дошли до интервью или дальше", funnel.interview],
        ["Конверсия в интервью или дальше", percent(analytics.interview_conversion)],
        ["Конверсия в офферы", percent(analytics.offer_conversion)]
      ].map(([label, value]) => <div className="stat-card" key={label}><span>{label}</span><strong>{value}</strong></div>)}
    </div>
    <section className="panel">
      <h2>Воронка откликов</h2>
      <p className="planner-caption">Количество уникальных вакансий, достигших этапа или более позднего этапа. Учитывается история статусов, даже если итог — отказ. Пропущенные этапы считаются достигнутыми при переходе на более поздний.</p>
      {Object.entries({ applied: "Отклики", hr_screening: "HR-скрининг или дальше", interview: "Интервью или дальше", offer: "Офферы" }).map(([key, title]) =>
        <div className="analytics-funnel-row" key={key}>
          <span>{title}</span>
          <div className="bar-track"><div className={`bar-fill ${key}`} style={{ width: `${100 * funnel[key] / Math.max(1, funnel.applied)}%` }} /></div>
          <strong>{funnel[key]}</strong>
        </div>)}
    </section>
    <section className="panel">
      <h2>Динамика откликов за 12 недель</h2>
      <div className="weekly-chart-scroll"><div className="weekly-chart">
        {analytics.weekly_applications.map(item => <div className="week-column" key={item.week}>
          <div className="week-bar-track"><div className="week-bar" style={{ height: `${100 * item.count / maxCount}%` }} title={`${item.week}: ${item.count}`}><span>{item.count}</span></div></div>
          <span className="week-label">{item.week.slice(8)}.{item.week.slice(5, 7)}</span>
        </div>)}
      </div></div>
      <p className="planner-caption">По дате отклика или первому зафиксированному переходу в статус «Отклик отправлен». Без известной даты: {analytics.unknown_application_dates}. Вне периода графика: {analytics.outside_chart_period}.</p>
    </section>
  </>;
}

function DeadlineBadge({ info }) {
  return info && <span className={`deadline-badge ${info.state}`}>{info.label}</span>;
}

function DeadlineList({ entries, companyName, onEdit }) {
  if (!entries.length) return <p>Нет вакансий с активными дедлайнами.</p>;
  return <div className="planning-list">
    {entries.map(({ item, info }) => (
      <div className="planning-row" key={item.id}>
        <div className="planning-title">
          <strong>{item.title}</strong>
          <small>{companyName(item.company_id)}</small>
        </div>
        <span className="planning-date">{formatDate(item.deadline)}</span>
        <DeadlineBadge info={info} />
        <button className="secondary" onClick={() => onEdit(item)}>Изменить</button>
      </div>
    ))}
  </div>;
}

function InterviewList({ entries, applicationName, onEdit }) {
  if (!entries.length) return <p>Нет предстоящих собеседований.</p>;
  return <div className="planning-list">
    {entries.map(item => (
      <div className="planning-row" key={item.id}>
        <div className="planning-title">
          <strong>{applicationName(item.application_id)}</strong>
          <small>{stages[item.stage]}</small>
        </div>
        <span className="planning-date">{formatDate(item.scheduled_at)}</span>
        <button className="secondary" onClick={() => onEdit(item)}>Изменить</button>
      </div>
    ))}
  </div>;
}

function KanbanBoard({ items, companyName, onStatus, onEdit, onHistory, onFavorite, busy, now }) {
  const [dragged, setDragged] = useState(null);
  const [target, setTarget] = useState(null);

  function drop(event, status) {
    event.preventDefault();
    const item = items.find(a => a.id === dragged);
    setDragged(null);
    setTarget(null);
    if (!busy && item && item.status !== status) onStatus(item.id, status);
  }

  return (
    <div className="kanban-scroll">
      <div className="kanban-board">
        {groupApplications(items, statuses).map(({ status, items: cards }) => (
          <section className={`kanban-column ${target === status ? "drop-target" : ""}`}
            key={status}
            onDragOver={event => {
              if (dragged === null || busy) return;
              event.preventDefault();
              event.dataTransfer.dropEffect = "move";
              setTarget(status);
            }}
            onDragLeave={event => {
              if (!(event.relatedTarget instanceof Node) || !event.currentTarget.contains(event.relatedTarget)) setTarget(null);
            }}
            onDrop={event => drop(event, status)}>
            <div className="kanban-heading">
              <span className={`status-dot ${status}`} />
              <strong>{statuses[status]}</strong>
              <span className="column-count">{cards.length}</span>
            </div>
            {!cards.length && <div className="kanban-empty">Нет вакансий</div>}
            {cards.map(item => (
              <article key={item.id} className={`kanban-card ${dragged === item.id ? "dragging" : ""}`}
                draggable={!busy}
                onDragStart={event => {
                  event.dataTransfer.effectAllowed = "move";
                  event.dataTransfer.setData("text/plain", String(item.id));
                  setDragged(item.id);
                }}
                onDragEnd={() => { setDragged(null); setTarget(null); }}>
                <div className="vacancy-title-row"><strong>{item.title}</strong><FavoriteButton item={item} onToggle={onFavorite} busy={busy} /></div>
                <small>{companyName(item.company_id)}</small>
                <PriorityBadge value={item.priority} />
                <div className="kanban-meta">{formatSalary(item)}</div>
                {item.deadline && <small>Дедлайн: {formatDate(item.deadline)}</small>}
                <DeadlineBadge info={deadlineInfo(item, now)} />
                <select aria-label={`Статус: ${item.title}`}
                  className={`status ${item.status}`} value={item.status}
                  disabled={busy} onChange={event => onStatus(item.id, event.target.value)}>
                  {Object.entries(statuses).map(([key, label]) =>
                    <option key={key} value={key}>{label}</option>)}
                </select>
                <div className="actions">
                  <button className="secondary" onClick={() => onEdit(item)}>Изменить</button>
                  <button className="secondary" onClick={() => onHistory(item.id)}>История</button>
                </div>
              </article>
            ))}
          </section>
        ))}
      </div>
    </div>
  );
}

function Field({ name, label, value, type = "text", required = false }) {
  return (
    <label className="field">
      {label}
      <input name={name} type={type} defaultValue={value ?? ""} required={required} />
    </label>
  );
}

function SelectField({ name, label, value, options }) {
  return (
    <label className="field">
      {label}
      <select name={name} defaultValue={value ?? ""} required>
        <option value="" disabled>Выберите значение</option>
        {Object.entries(options).map(([key, text]) => (
          <option key={key} value={key}>{text}</option>
        ))}
      </select>
    </label>
  );
}

function Editor({ editor, data, onSave, onClose, busy, error }) {
  const { kind, item = {} } = editor;
  const companies = Object.fromEntries(data.companies.map(c => [c.id, c.name]));
  const applications = Object.fromEntries(data.applications.map(a => [a.id, a.title]));

  function submit(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    function readText(name) {
      const value = String(form.get(name) ?? "").trim();
      return value || null;
    }

    function readNumber(name) {
      const value = form.get(name);
      if (value === "" || value == null) return null;
      return Number(value);
    }
    let payload;
    if (kind === "company") {
      payload = {
        name: readText("name"), website: readText("website"),
        industry: readText("industry"), description: readText("description")
      };
    }
    if (kind === "application") {
      payload = {
        company_id: readNumber("company_id"), title: readText("title"),
        description: readText("description"), location: readText("location"),
        job_url: readText("job_url"), employment_type: readText("employment_type"),
        salary_min: readNumber("salary_min"), salary_max: readNumber("salary_max"),
        currency: readText("currency") || "RUB",
        priority: readText("priority") || "medium",
        is_favorite: form.get("is_favorite") === "on",
        applied_at: readText("applied_at"), deadline: readText("deadline")
      };
      if (!item.id) payload.status = readText("status") || "saved";
    }
    if (kind === "interview") {
      payload = {
        scheduled_at: readText("scheduled_at"), stage: readText("stage"),
        outcome: readText("outcome"), meeting_link: readText("meeting_link"),
        notes: readText("notes")
      };
      if (!item.id) payload.application_id = readNumber("application_id");
    }
    onSave(payload);
  }

  return (
    <div className="overlay">
      <section className="modal">
        <div className="section-header">
          <h2>{item.id ? "Редактирование" : "Добавление записи"}</h2>
          <button className="secondary" onClick={onClose}>Закрыть</button>
        </div>
        {error && <div className="error">{error}</div>}
        <form onSubmit={submit}>
          {kind === "company" && (
            <>
              <Field name="name" label="Название компании" value={item.name} required />
              <Field name="website" label="Сайт" value={item.website} />
              <Field name="industry" label="Отрасль" value={item.industry} />
              <Field name="description" label="Описание" value={item.description} />
            </>
          )}
          {kind === "application" && (
            <>
              <SelectField name="company_id" label="Компания" value={item.company_id} options={companies} />
              <Field name="title" label="Должность" value={item.title} required />
              <Field name="description" label="Описание" value={item.description} />
              <Field name="location" label="Город" value={item.location} />
              <Field name="job_url" label="Ссылка на вакансию" value={item.job_url} />
              <Field name="employment_type" label="Формат работы" value={item.employment_type} />
              <div className="two-fields">
                <Field name="salary_min" label="Зарплата от" type="number" value={item.salary_min} />
                <Field name="salary_max" label="Зарплата до" type="number" value={item.salary_max} />
              </div>
              <Field name="currency" label="Валюта" value={item.currency || "RUB"} />
              <SelectField name="priority" label="Приоритет" value={item.priority || "medium"} options={priorities} />
              <label className="favorite-check"><input type="checkbox" name="is_favorite" defaultChecked={Boolean(item.is_favorite)} /> Избранное</label>
              {!item.id && <SelectField name="status" label="Статус" value="saved" options={statuses} />}
              <Field name="applied_at" label="Дата отклика" type="datetime-local" value={item.applied_at?.slice(0, 16)} />
              <Field name="deadline" label="Дедлайн" type="datetime-local" value={item.deadline?.slice(0, 16)} />
            </>
          )}
          {kind === "interview" && (
            <>
              {!item.id && <SelectField name="application_id" label="Вакансия" options={applications} />}
              <Field name="scheduled_at" label="Дата и время" type="datetime-local" value={item.scheduled_at?.slice(0, 16)} required />
              <SelectField name="stage" label="Этап" value={item.stage || "hr"} options={stages} />
              <SelectField name="outcome" label="Результат" value={item.outcome || "planned"} options={outcomes} />
              <Field name="meeting_link" label="Ссылка на встречу" value={item.meeting_link} />
              <Field name="notes" label="Заметки" value={item.notes} />
            </>
          )}
          <button className="primary" type="submit" disabled={busy}>
            {busy ? "Сохранение..." : "Сохранить"}
          </button>
        </form>
      </section>
    </div>
  );
}

export default function App() {
  const [page, setPage] = useState("Dashboard");
  const [data, setData] = useState({
    companies: [], applications: [], interviews: [], statistics: {}, analytics: null
  });
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState("");
  const [priorityFilter, setPriorityFilter] = useState("");
  const [favoritesOnly, setFavoritesOnly] = useState(false);
  const [view, setView] = useState("table");
  const [editor, setEditor] = useState(null);
  const [history, setHistory] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [now, setNow] = useState(() => new Date());

  useEffect(() => {
    loadData().then(setData).catch(error => setError(error.message));
  }, []);

  useEffect(() => {
    const timer = window.setInterval(() => setNow(new Date()), 60_000);
    return () => window.clearInterval(timer);
  }, []);

  const { companies, applications, interviews, statistics, analytics } = data;
  const companyName = id => companies.find(c => c.id === id)?.name || "—";
  const applicationName = id => applications.find(a => a.id === id)?.title || "—";

  function openEditor(value) {
    setError("");
    setEditor(value);
  }

  async function saveChanges(action) {
    setError("");
    setBusy(true);
    try {
      await action();
      setData(await loadData());
      setHistory(null);
    } catch (error) {
      setError(error.message);
    } finally {
      setBusy(false);
    }
  }

  async function save(payload) {
    const { kind, item } = editor;
    await saveChanges(async () => {
      if (kind === "company") {
        if (item?.id) await api.updateCompany(item.id, payload);
        else await api.createCompany(payload);
      }
      if (kind === "application") {
        if (item?.id) await api.updateApplication(item.id, payload);
        else await api.createApplication(payload);
      }
      if (kind === "interview") {
        if (item?.id) await api.updateInterview(item.id, payload);
        else await api.createInterview(payload);
      }
      setEditor(null);
    });
  }

  function toggleFavorite(item) {
    if (!busy) saveChanges(() => api.updatePreferences(item.id, { is_favorite: !item.is_favorite }));
  }

  function changeStatus(id, status) {
    if (busy || applications.find(a => a.id === id)?.status === status) return;
    const comment = window.prompt("Комментарий к изменению статуса:", "");
    if (comment === null) return;
    saveChanges(() => api.updateStatus(id, { status, comment: comment || null }));
  }

  async function showHistory(id) {
    try {
      setError("");
      setHistory({
        title: applicationName(id),
        items: await api.getHistory(id)
      });
    } catch (error) {
      setError(error.message);
    }
  }

  const filtered = applications.filter(item => {
    const text = `${item.title} ${companyName(item.company_id)}`.toLowerCase();
    if (!text.includes(search.toLowerCase())) return false;
    if (filter && item.status !== filter) return false;
    if (priorityFilter && item.priority !== priorityFilter) return false;
    if (favoritesOnly && !item.is_favorite) return false;
    return true;
  });

  const deadlines = getDeadlines(applications, now);
  const overdue = deadlines.filter(entry => entry.info.state === "overdue");
  const urgent = deadlines.filter(entry => entry.info.state === "urgent");
  const { upcoming, past } = getPlannedInterviews(interviews, now);
  const editVacancy = item => openEditor({ kind: "application", item });
  const editInterview = item => openEditor({ kind: "interview", item });

  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="brand">
          <div className="logo">IT</div>
          <div><strong>Internship</strong><span>Tracker</span></div>
        </div>
        <nav>
          {pages.map(name => (
            <button key={name}
              className={page === name ? "nav active" : "nav"}
              onClick={() => { setPage(name); setHistory(null); }}>
              {name}
            </button>
          ))}
        </nav>
        <div className="sidebar-footer">Internship Tracker · v1.2</div>
      </aside>

      <main className="main">
        <header className="header">
          <h1>{page}</h1>
          <span className="subtitle">Управление карьерными возможностями</span>
          {import.meta.env.VITE_PUBLIC_DEMO === "true" && (
            <p className="demo-notice">Демонстрационная версия. Данные общие для всех посетителей. Не добавляйте личную информацию.</p>
          )}
        </header>
        {error && !editor && <div className="error">{error}</div>}

        {page === "Dashboard" && (
          <>
            <div className="stats">
              {[
                ["Всего вакансий", statistics.total_applications],
                ["Компаний", statistics.total_companies],
                ["Собеседований", statistics.total_interviews],
                ["Офферов", statistics.total_offers]
              ].map(([label, value]) => (
                <div className="stat-card" key={label}>
                  <span>{label}</span><strong>{value ?? 0}</strong>
                </div>
              ))}
            </div>
            <section className="panel">
              <div className="section-header">
                <h2>На что обратить внимание</h2>
                <button className="secondary" onClick={() => setPage("Планер")}>Открыть планер</button>
              </div>
              <div className="attention-grid">
                {[
                  ["Просрочено дедлайнов", overdue.length, "overdue"],
                  ["Дедлайны в ближайшие 24 ч", urgent.length, "urgent"],
                  ["Предстоящие интервью", upcoming.length, "neutral"],
                  ["Интервью без результата", past.length, "neutral"]
                ].map(([label, count, tone]) => (
                  <button key={label} className={`attention-card ${tone}`}
                    onClick={() => setPage("Планер")}>
                    <span>{label}</span><strong>{count}</strong>
                  </button>
                ))}
              </div>
            </section>
            <section className="panel">
              <h2>Вакансии по статусам</h2>
              {Object.entries(statuses).map(([key, label]) => {
                const count = statistics.by_status?.[key] || 0;
                const total = statistics.total_applications || 1;
                return (
                  <div className="bar-row" key={key}>
                    <span>{label}</span>
                    <div className="bar-track">
                      <div className={`bar-fill ${key}`} style={{ width: `${count / total * 100}%` }} />
                    </div>
                    <strong>{count}</strong>
                  </div>
                );
              })}
            </section>
            <section className="panel">
              <div className="section-header">
                <h2>Дедлайны откликов</h2>
                <button className="secondary" onClick={() => setPage("Планер")}>Все события</button>
              </div>
              <DeadlineList entries={deadlines.slice(0, 5)} companyName={companyName} onEdit={editVacancy} />
            </section>
            <section className="panel">
              <h2>Ближайшие собеседования</h2>
              <InterviewList entries={upcoming.slice(0, 5)} applicationName={applicationName} onEdit={editInterview} />
            </section>
          </>
        )}

        {page === "Вакансии" && (
          <section className="panel">
            <div className="section-header">
              <input placeholder="Поиск по вакансии или компании" value={search}
                onChange={event => setSearch(event.target.value)} />
              <select value={filter} onChange={event => setFilter(event.target.value)}>
                <option value="">Все статусы</option>
                {Object.entries(statuses).map(([key, label]) => (
                  <option value={key} key={key}>{label}</option>
                ))}
              </select>
              <button className="primary" disabled={!companies.length}
                onClick={() => openEditor({ kind: "application" })}>+ Добавить вакансию</button>
            </div>
            {!companies.length && <p>Сначала добавьте компанию.</p>}
            <div className="view-toolbar">
              <select aria-label="Приоритет" value={priorityFilter} onChange={event => setPriorityFilter(event.target.value)}>
                <option value="">Все приоритеты</option>
                {Object.entries(priorities).map(([key, label]) => <option value={key} key={key}>{label}</option>)}
              </select>
              <label className="favorite-check toolbar-check"><input type="checkbox" checked={favoritesOnly} onChange={event => setFavoritesOnly(event.target.checked)} /> Только избранные</label>
              <a className="secondary export-link" href={api.exportUrl} download>Экспорт всех вакансий в CSV</a>
              <div className="view-switch" aria-label="Вид вакансий">
                <button type="button" aria-pressed={view === "table"} className={view === "table" ? "selected" : ""} onClick={() => setView("table")}>Таблица</button>
                <button type="button" aria-pressed={view === "board"} className={view === "board" ? "selected" : ""} onClick={() => { setView("board"); setFilter(""); }}>Kanban</button>
              </div>
              {view === "board" && <small>Перетащите карточку или выберите новый статус в списке.</small>}
            </div>
            {view === "board" ? (
              <KanbanBoard items={filtered} companyName={companyName} onStatus={changeStatus}
                onEdit={editVacancy} onHistory={showHistory} onFavorite={toggleFavorite} busy={busy} now={now} />
            ) : <div className="table-scroll">
              <table>
                <thead><tr>
                  <th>Должность</th><th>Компания</th><th>Зарплата</th><th>Приоритет</th><th>Дедлайн</th><th>Статус</th><th>Действия</th>
                </tr></thead>
                <tbody>
                  {filtered.map(item => (
                    <tr key={item.id}>
                      <td><div className="vacancy-title-row"><FavoriteButton item={item} onToggle={toggleFavorite} busy={busy} /><strong>{item.title}</strong></div></td>
                      <td>{companyName(item.company_id)}</td>
                      <td>{formatSalary(item)}</td>
                      <td><PriorityBadge value={item.priority} /></td>
                      <td><div className="deadline-cell">
                        <span>{formatDate(item.deadline)}</span>
                        <DeadlineBadge info={deadlineInfo(item, now)} />
                      </div></td>
                      <td>
                        <select className={`status ${item.status}`} value={item.status}
                          disabled={busy} onChange={event => changeStatus(item.id, event.target.value)}>
                          {Object.entries(statuses).map(([key, label]) => (
                            <option key={key} value={key}>{label}</option>
                          ))}
                        </select>
                      </td>
                      <td><div className="actions">
                        <button className="secondary" onClick={() => openEditor({ kind: "application", item })}>Изменить</button>
                        <button className="secondary" onClick={() => showHistory(item.id)}>История</button>
                        <button className="danger" disabled={busy} onClick={() => {
                          if (window.confirm("Удалить вакансию и связанные данные?")) saveChanges(() => api.deleteApplication(item.id));
                        }}>Удалить</button>
                      </div></td>
                    </tr>
                  ))}
                </tbody>
              </table>
              {!filtered.length && <p>Вакансии не найдены.</p>}
            </div>}
          </section>
        )}

        {page === "Планер" && (
          <>
            <section className="panel">
              <div className="section-header">
                <h2>Дедлайны откликов</h2>
                <button className="secondary" onClick={() => setPage("Вакансии")}>К вакансиям</button>
              </div>
              <p className="planner-caption">Дедлайны ещё не отправленных откликов, от самых ранних к поздним.</p>
              <DeadlineList entries={deadlines} companyName={companyName} onEdit={editVacancy} />
            </section>
            <section className="panel">
              <h2>Предстоящие собеседования</h2>
              <InterviewList entries={upcoming} applicationName={applicationName} onEdit={editInterview} />
            </section>
            {past.length > 0 && <section className="panel">
              <h2>Прошедшие собеседования без результата</h2>
              <p className="planner-caption">Укажите результат, чтобы расписание осталось актуальным.</p>
              <InterviewList entries={past} applicationName={applicationName} onEdit={editInterview} />
            </section>}
          </>
        )}

        {page === "Аналитика" && <AnalyticsPanel analytics={analytics} />}

        {page === "Компании" && (
          <section className="panel">
            <div className="section-header">
              <h2>Список компаний</h2>
              <button className="primary" onClick={() => openEditor({ kind: "company" })}>+ Добавить компанию</button>
            </div>
            <div className="company-grid">
              {companies.map(company => (
                <div className="company-card" key={company.id}>
                  <div className="company-logo">{company.name[0]?.toUpperCase() || "?"}</div>
                  <h3>{company.name}</h3>
                  <p>{company.industry || "Отрасль не указана"}</p>
                  <small>{company.website}</small>
                  <p>{company.description}</p>
                  <small>Вакансий: {applications.filter(item => item.company_id === company.id).length}</small>
                  <div className="actions company-actions">
                    <button className="secondary" disabled={busy} onClick={() => openEditor({ kind: "company", item: company })}>Изменить</button>
                    <button className="danger" disabled={busy || applications.some(item => item.company_id === company.id)}
                      title={applications.some(item => item.company_id === company.id) ? "Сначала перенесите или удалите вакансии" : "Удалить компанию"}
                      onClick={() => { if (window.confirm("Удалить компанию?")) saveChanges(() => api.deleteCompany(company.id)); }}>Удалить</button>
                  </div>
                  {applications.some(item => item.company_id === company.id) && <small className="company-note">Удаление доступно после переноса или удаления вакансий.</small>}
                </div>
              ))}
            </div>
          </section>
        )}

        {page === "Собеседования" && (
          <section className="panel">
            <div className="section-header">
              <h2>Расписание</h2>
              <button className="primary" disabled={!applications.length}
                onClick={() => openEditor({ kind: "interview" })}>+ Собеседование</button>
            </div>
            {!applications.length && <p>Сначала добавьте вакансию.</p>}
            <div className="table-scroll">
              <table>
                <thead><tr>
                  <th>Вакансия</th><th>Дата и время</th><th>Этап</th><th>Результат</th><th>Действия</th>
                </tr></thead>
                <tbody>
                  {interviews.map(item => (
                    <tr key={item.id}>
                      <td>{applicationName(item.application_id)}</td>
                      <td>{formatDate(item.scheduled_at)}</td>
                      <td>{stages[item.stage]}</td>
                      <td>{outcomes[item.outcome]}</td>
                      <td><div className="actions">
                        <button className="secondary" onClick={() => openEditor({ kind: "interview", item })}>Изменить</button>
                        <button className="danger" disabled={busy} onClick={() => {
                          if (window.confirm("Удалить собеседование?")) saveChanges(() => api.deleteInterview(item.id));
                        }}>Удалить</button>
                      </div></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        )}

        {editor && (
          <Editor editor={editor} data={data} onSave={save} error={error}
            onClose={() => { if (!busy) { setEditor(null); setError(""); } }} busy={busy} />
        )}

        {history && (
          <div className="overlay">
            <section className="modal">
              <div className="section-header">
                <h2>История: {history.title}</h2>
                <button className="secondary" onClick={() => setHistory(null)}>Закрыть</button>
              </div>
              {!history.items.length && <p>Изменений пока нет.</p>}
              {history.items.map(item => (
                <div className="history-item" key={item.id}>
                  <strong>{statuses[item.old_status] || "Начальный статус"}{" → "}{statuses[item.new_status]}</strong>
                  <p>{item.comment}</p>
                  <small>{formatDate(item.changed_at)}</small>
                </div>
              ))}
            </section>
          </div>
        )}
      </main>
    </div>
  );
}
