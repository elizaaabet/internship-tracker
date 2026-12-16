import { useEffect, useState } from "react";
import { api } from "./services/api";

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

const pages = ["Dashboard", "Вакансии", "Компании", "Собеседования"];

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
  const [companies, applications, interviews, statistics] = await Promise.all([
    api.getCompanies(),
    api.getApplications(),
    api.getInterviews(),
    api.getStatistics()
  ]);
  return { companies, applications, interviews, statistics };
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
    const str = name => String(form.get(name) ?? "").trim() || null;
    const num = name => {
      const value = form.get(name);
      return value === "" || value == null ? null : Number(value);
    };
    let payload;
    if (kind === "company") {
      payload = {
        name: str("name"), website: str("website"),
        industry: str("industry"), description: str("description")
      };
    }
    if (kind === "application") {
      payload = {
        company_id: num("company_id"), title: str("title"),
        description: str("description"), location: str("location"),
        job_url: str("job_url"), employment_type: str("employment_type"),
        salary_min: num("salary_min"), salary_max: num("salary_max"),
        currency: str("currency") || "RUB",
        applied_at: str("applied_at"), deadline: str("deadline")
      };
      if (!item.id) payload.status = str("status") || "saved";
    }
    if (kind === "interview") {
      payload = {
        scheduled_at: str("scheduled_at"), stage: str("stage"),
        outcome: str("outcome"), meeting_link: str("meeting_link"),
        notes: str("notes")
      };
      if (!item.id) payload.application_id = num("application_id");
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
              <Field name="name" label="Название компании" required />
              <Field name="website" label="Сайт" />
              <Field name="industry" label="Отрасль" />
              <Field name="description" label="Описание" />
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
    companies: [], applications: [], interviews: [], statistics: {}
  });
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState("");
  const [editor, setEditor] = useState(null);
  const [history, setHistory] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    loadData().then(setData).catch(error => setError(error.message));
  }, []);

  const { companies, applications, interviews, statistics } = data;
  const companyName = id => companies.find(c => c.id === id)?.name || "—";
  const applicationName = id => applications.find(a => a.id === id)?.title || "—";

  function openEditor(value) {
    setError("");
    setEditor(value);
  }

  async function run(action) {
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
    await run(async () => {
      if (kind === "company") await api.createCompany(payload);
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

  function changeStatus(id, status) {
    const comment = window.prompt("Комментарий к изменению статуса:", "");
    if (comment === null) return;
    run(() => api.updateStatus(id, { status, comment: comment || null }));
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
    return text.includes(search.toLowerCase()) && (!filter || item.status === filter);
  });

  const upcoming = interviews.filter(item =>
    item.outcome === "planned" && new Date(item.scheduled_at) >= new Date()
  );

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
        <div className="sidebar-footer">Internship Tracker · v1.0</div>
      </aside>

      <main className="main">
        <header className="header">
          <h1>{page}</h1>
          <span className="subtitle">Управление карьерными возможностями</span>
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
              <h2>Ближайшие собеседования</h2>
              {!upcoming.length && <p>Нет предстоящих собеседований.</p>}
              {upcoming.map(item => (
                <div className="interview-row" key={item.id}>
                  <strong>{applicationName(item.application_id)}</strong>
                  <span>{stages[item.stage]}</span>
                  <span>{formatDate(item.scheduled_at)}</span>
                </div>
              ))}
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
            <div className="table-scroll">
              <table>
                <thead><tr>
                  <th>Должность</th><th>Компания</th><th>Зарплата</th><th>Статус</th><th>Действия</th>
                </tr></thead>
                <tbody>
                  {filtered.map(item => (
                    <tr key={item.id}>
                      <td><strong>{item.title}</strong></td>
                      <td>{companyName(item.company_id)}</td>
                      <td>{formatSalary(item)}</td>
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
                          if (window.confirm("Удалить вакансию и связанные данные?")) run(() => api.deleteApplication(item.id));
                        }}>Удалить</button>
                      </div></td>
                    </tr>
                  ))}
                </tbody>
              </table>
              {!filtered.length && <p>Вакансии не найдены.</p>}
            </div>
          </section>
        )}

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
                          if (window.confirm("Удалить собеседование?")) run(() => api.deleteInterview(item.id));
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
