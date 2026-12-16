// The deadline is the last moment to apply. Already submitted applications
// do not need an application-deadline warning.
export function deadlineInfo(item, now = new Date()) {
  if (item.status !== "saved" || !item.deadline) return null;
  const time = new Date(item.deadline).getTime();
  if (!Number.isFinite(time)) return null;
  const remaining = time - new Date(now).getTime();
  if (remaining < 0) return { state: "overdue", label: "Просрочено", time };
  if (remaining <= 24 * 60 * 60 * 1000)
    return { state: "urgent", label: "Менее 24 ч", time };
  if (remaining <= 7 * 24 * 60 * 60 * 1000)
    return { state: "soon", label: "В течение недели", time };
  return { state: "later", label: "Запланировано", time };
}

export function getDeadlines(applications, now = new Date()) {
  return applications
    .map(item => ({ item, info: deadlineInfo(item, now) }))
    .filter(entry => entry.info !== null)
    .sort((a, b) => a.info.time - b.info.time);
}

export function getPlannedInterviews(interviews, now = new Date()) {
  const cutoff = new Date(now).getTime();
  const planned = interviews.filter(item =>
    item.outcome === "planned" && item.scheduled_at &&
    Number.isFinite(new Date(item.scheduled_at).getTime())
  ).sort((a, b) => new Date(a.scheduled_at) - new Date(b.scheduled_at));
  return {
    upcoming: planned.filter(item => new Date(item.scheduled_at).getTime() >= cutoff),
    past: planned.filter(item => new Date(item.scheduled_at).getTime() < cutoff)
  };
}

export function groupApplications(applications, statuses) {
  return Object.keys(statuses).map(status => ({
    status,
    items: applications.filter(item => item.status === status)
  }));
}
