const DAY_MS = 24 * 60 * 60 * 1000;

export function deadlineInfo(item, now = new Date()) {
  if (item.status !== "saved" || !item.deadline) return null;

  const time = new Date(item.deadline).getTime();
  if (!Number.isFinite(time)) return null;

  const remaining = time - new Date(now).getTime();
  if (remaining < 0) {
    return { state: "overdue", label: "Просрочено", time };
  }
  if (remaining <= DAY_MS) {
    return { state: "urgent", label: "Менее 24 ч", time };
  }
  if (remaining <= 7 * DAY_MS) {
    return { state: "soon", label: "В течение недели", time };
  }
  return { state: "later", label: "Запланировано", time };
}

export function getDeadlines(applications, now = new Date()) {
  const deadlines = [];

  for (const item of applications) {
    const info = deadlineInfo(item, now);
    if (info !== null) {
      deadlines.push({ item, info });
    }
  }

  return deadlines.sort((a, b) => a.info.time - b.info.time);
}

export function getPlannedInterviews(interviews, now = new Date()) {
  const cutoff = new Date(now).getTime();
  const planned = interviews.filter(item => {
    if (item.outcome !== "planned" || !item.scheduled_at) return false;
    return Number.isFinite(new Date(item.scheduled_at).getTime());
  });
  planned.sort((a, b) => new Date(a.scheduled_at) - new Date(b.scheduled_at));

  const upcoming = [];
  const past = [];
  for (const item of planned) {
    const time = new Date(item.scheduled_at).getTime();
    if (time >= cutoff) {
      upcoming.push(item);
    } else if (time < cutoff) {
      past.push(item);
    }
  }
  return { upcoming, past };
}

export function groupApplications(applications, statuses) {
  return Object.keys(statuses).map(status => ({
    status,
    items: applications.filter(item => item.status === status)
  }));
}
