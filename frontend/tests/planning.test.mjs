import { test } from "node:test";
import assert from "node:assert/strict";
import { deadlineInfo, getDeadlines, getPlannedInterviews, groupApplications } from "../src/planning.mjs";

const now = new Date("2026-12-17T12:00:00Z");
const vacancy = (id, deadline, status = "saved") => ({ id, deadline, status });

test("deadline alerts distinguish overdue, urgent, soon, and later", () => {
  assert.equal(deadlineInfo(vacancy(1, "2026-12-17T11:59:00Z"), now).state, "overdue");
  assert.equal(deadlineInfo(vacancy(1, "2026-12-17T12:00:00Z"), now).state, "urgent");
  assert.equal(deadlineInfo(vacancy(1, "2026-12-18T12:00:00Z"), now).state, "urgent");
  assert.equal(deadlineInfo(vacancy(1, "2026-12-24T12:00:00Z"), now).state, "soon");
  assert.equal(deadlineInfo(vacancy(1, "2026-12-24T12:00:01Z"), now).state, "later");
});

test("only saved vacancies with valid deadlines appear, sorted chronologically", () => {
  const list = [
    vacancy(1, "2026-12-24T12:00:00Z"),
    vacancy(2, "2026-12-17T11:00:00Z"),
    vacancy(3, "2026-12-17T11:00:00Z", "applied"),
    vacancy(4, null),
    vacancy(5, "invalid"),
    vacancy(6, "2026-12-17T11:00:00Z", "rejected")
  ];
  assert.deepEqual(getDeadlines(list, now).map(x => x.item.id), [2, 1]);
});

test("interviews are sorted and split into upcoming and past planned events", () => {
  const list = [
    { id: 1, outcome: "planned", scheduled_at: "2026-12-20T12:00:00Z" },
    { id: 2, outcome: "planned", scheduled_at: "2026-12-18T12:00:00Z" },
    { id: 3, outcome: "planned", scheduled_at: "2026-12-16T12:00:00Z" },
    { id: 4, outcome: "cancelled", scheduled_at: "2026-12-17T12:00:00Z" },
    { id: 5, outcome: "planned", scheduled_at: null }
  ];
  const result = getPlannedInterviews(list, now);
  assert.deepEqual(result.upcoming.map(x => x.id), [2, 1]);
  assert.deepEqual(result.past.map(x => x.id), [3]);
});

test("Kanban groups vacancies by existing status, including empty columns", () => {
  const groups = groupApplications([
    { id: 1, status: "saved" }, { id: 2, status: "applied" }
  ], { saved: "Сохранено", applied: "Отклик", offer: "Оффер" });
  assert.deepEqual(groups.map(g => [g.status, g.items.map(x => x.id)]),
    [["saved", [1]], ["applied", [2]], ["offer", []]]);
});
