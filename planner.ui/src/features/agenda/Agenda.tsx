"use client";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { useLanguage } from "@/context/language-context";
import { Language } from "@/types/language";
import DatePicker, { todayIso } from "@/components/DatePicker";
import { getGoalsProgress } from "@/features/reports/api/report-api";
import { GoalProgressModel } from "@/features/reports/types/goals-progress-report-model";
import { getGoalTree } from "@/features/goals/api/goal-tree-api";
import {
  dailyPlanApi,
  editDailySchedule,
  weeklyPlanApi,
} from "@/features/goals/api/plan-level-apis";
import {
  GoalTreeModel,
  DailyPlanTreeModel,
} from "@/features/goals/types/goal-tree-model";
import { MessageKey } from "@/types/message-key";
import "./agenda.css";

function useWords() {
  const { language } = useLanguage();
  return (en: string, fa: string) => (language === Language.fa ? fa : en);
}

export default function Agenda() {
  const w = useWords();
  const [goals, setGoals] = useState<GoalProgressModel[]>();
  const [goal, setGoal] = useState("");
  const [failed, setFailed] = useState(false);
  const [reload, setReload] = useState(0);
  useEffect(() => {
    let active = true;
    getGoalsProgress()
      .then((r) => {
        if (!r.success) throw Error();
        if (!active) return;
        const list = r.result.goals;
        setGoals(list);
        setGoal(
          (
            list.find((g) => g.id === localStorage.getItem("agenda.goal")) ??
            list.find((g) => !g.isCompleted) ??
            list[0]
          )?.id ?? "",
        );
      })
      .catch(() => {
        if (active) setFailed(true);
      });
    return () => {
      active = false;
    };
  }, [reload]);
  return (
    <article className="agenda">
      <header className="folio">
        <strong>{w("Weekly planner", "هفته‌نامه")}</strong>
        <Link href="/dashboard">{w("Progress report", "گزارش پیشرفت")}{"\u00a0↗"}</Link>
      </header>
      {failed ? (
        <button
          onClick={() => {
            setFailed(false);
            setReload(reload + 1);
          }}
        >
          {w("Retry loading goals", "دریافت دوباره اهداف")}
        </button>
      ) : !goals ? (
        <p role="status">
          {w("Opening your planner…", "در حال باز کردن برنامه…")}
        </p>
      ) : !goal ? (
        <Link href="/goals">
          {w("Create your first goal", "ایجاد اولین هدف")}
        </Link>
      ) : (
        <Week key={goal} goal={goal} />
      )}
      {goals && goals.length > 1 && (
        <label>
          {w("Planning goal", "هدف برنامه")}
          <select
            value={goal}
            onChange={(e) => {
              setGoal(e.target.value);
              localStorage.setItem("agenda.goal", e.target.value);
            }}
          >
            {goals.map((g) => (
              <option key={g.id} value={g.id}>
                {g.title}
              </option>
            ))}
          </select>
        </label>
      )}
    </article>
  );
}

type Form = {
  kind: "day" | "week";
  parent: string;
  title: string;
  due: string;
  day?: DailyPlanTreeModel;
};
function Week({ goal }: { goal: string }) {
  const w = useWords();
  const [tree, setTree] = useState<GoalTreeModel>();
  const [loadError, setLoadError] = useState(false);
  const [revision, setRevision] = useState(0);
  const [selected, setSelected] = useState(
    () => localStorage.getItem("agenda.week." + goal) ?? "",
  );
  const [month, setMonth] = useState("");
  const [form, setForm] = useState<Form>();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(false);
  const [completed, setCompleted] = useState<string[]>([]);
  const [announcement, setAnnouncement] = useState("");
  const actionButton = useRef<HTMLButtonElement>(null);
  const taskHeading = useRef<HTMLHeadingElement>(null);
  const followCompletion = useRef(false);
  useEffect(() => {
    if (!followCompletion.current) return;
    followCompletion.current = false;
    (actionButton.current ?? taskHeading.current)?.focus();
  }, [completed]);
  const lock = useRef(false);
  const opener = useRef<HTMLElement | null>(null);
  const dialog = useRef<HTMLDialogElement>(null);
  const [uncertain, setUncertain] = useState(false);
  const reviewButton = useRef<HTMLButtonElement>(null);
  const [reviewed, setReviewed] = useState(false);
  useEffect(() => {
    if (uncertain && !reviewed) reviewButton.current?.focus();
  }, [uncertain, reviewed]);

  function draftKey(value: Form) {
    return `agenda.uncertain.${goal}.${value.kind}.${value.parent}`;
  }
  function retainDraft(value: Form, inspected: boolean) {
    sessionStorage.setItem(draftKey(value), JSON.stringify({form: value, reviewed: inspected}));
  }
  async function reviewPlans() {
    if (!form || busy) return;
    setBusy(true);
    setError(false);
    try {
      const fresh = await getGoalTree(goal);
      if (!fresh.success) throw Error();
      setTree(fresh.result);
      retainDraft(form, true);
      close(false);
    } catch {
      setError(true);
      reviewButton.current?.focus();
    } finally {
      setBusy(false);
    }
  }
  const today = todayIso();
  const format = (date: string, options: Intl.DateTimeFormatOptions) =>
    new Intl.DateTimeFormat(w("en-GB", "fa-IR"), options).format(
      new Date(date.slice(0, 10) + "T12:00:00"),
    );
  useEffect(() => {
    let active = true;
    getGoalTree(goal)
      .then((r) => {
        if (!r.success) throw Error();
        if (active) {
          setTree(r.result);
          setCompleted([]);
          setLoadError(false);
        }
      })
      .catch(() => {
        if (active) setLoadError(true);
      });
    return () => {
      active = false;
    };
  }, [goal, revision]);
  function selectWeek(id: string) {
    setSelected(id);
    localStorage.setItem("agenda.week." + goal, id);
  }
  function open(value: Form) {
    opener.current = document.activeElement as HTMLElement;
    const stored = !value.day && sessionStorage.getItem(draftKey(value));
    const draft = stored ? JSON.parse(stored) as {form: Form; reviewed: boolean} : null;
    setUncertain(!!draft);
    setReviewed(draft?.reviewed ?? false);
    setForm(draft?.form ?? value);
    setError(false);
    dialog.current?.showModal();
  }
  function close(preserve = true) {
    if (preserve && uncertain && form) retainDraft(form, reviewed);
    dialog.current?.close();
    setForm(undefined);
    setError(false);
    opener.current?.focus();
  }
  async function write(action: () => Promise<void>) {
    if (lock.current) return;
    lock.current = true;
    setBusy(true);
    setError(false);
    try {
      await action();
      setRevision((n) => n + 1);
    } catch {
      setError(true);
    } finally {
      lock.current = false;
      setBusy(false);
    }
  }
  if (loadError)
    return (
      <button
        onClick={() => {
          setLoadError(false);
          setRevision((n) => n + 1);
        }}
      >
        {w("Retry loading week", "دریافت دوباره هفته")}
      </button>
    );
  if (!tree)
    return (
      <p role="status">{w("Loading your week…", "در حال دریافت هفته…")}</p>
    );
  const months = tree.yearlyPlans.flatMap((y) => y.monthlyPlans);
  const weeks = months.flatMap((m) => m.weeklyPlans);
  const week =
    weeks.find((v) => v.id === selected) ??
    weeks.find((v) =>
      v.dailyPlans.some(
        (d) => !d.isCompleted && d.dueDate.slice(0, 10) === today,
      ),
    ) ??
    weeks.find((v) => v.dueDate.slice(0, 10) >= today) ??
    weeks[0];
  const parent =
    months.find((m) => m.id === month) ??
    months.find((m) => m.weeklyPlans.some((v) => v.id === week?.id)) ??
    months[0];
  const rows = [...(week?.dailyPlans ?? [])].sort((a, b) =>
    a.dueDate.localeCompare(b.dueDate),
  );
  const next = rows.find(
    (d) =>
      !d.isCompleted && !completed.includes(d.id) && d.dueDate.slice(0, 10) === today,
  );
  function save() {
    if (uncertain || !form || !tree || !form.title.trim()) return;
    void write(async () => {
      const fields = {
        title: form.title.trim(),
        description: form.day?.description ?? "",
        dueDate: form.due + "T00:00:00",
        parentId: form.parent,
      };
      const api = form.kind === "week" ? weeklyPlanApi : dailyPlanApi;
      if (form.day) {
        if (!(await editDailySchedule(form.day.id, fields.title, fields.dueDate)).success)
          throw Error();
      } else {
        // Only explicit validation rejection proves that no insert was attempted.
        let result;
        try {
          result = await api.create(fields);
        } catch {
          retainDraft(form, false);
          setReviewed(false);
          setUncertain(true);
          throw Error();
        }
        if (!result.success) {
          if (result.messageKey !== MessageKey.Invalid_Input) {
            retainDraft(form, false);
            setReviewed(false);
            setUncertain(true);
          }
          throw Error();
        }
        if (form.kind === "week") selectWeek((result.result as { id: string }).id);
      }
      if (!form.day) sessionStorage.removeItem(draftKey(form));
      close(false);
    });
  }
  const failure = w(
    "Couldn’t save. Please try again.",
    "ذخیره نشد. دوباره تلاش کنید.",
  );
  return (
    <>
      <section className="day-spread">
        <div className="date-stamp">
          <span>{format(today, { weekday: "long" })}</span>
          <b>{format(today, { day: "numeric" })}</b>
          <span>{format(today, { month: "long", year: "numeric" })}</span>
        </div>
        <div className="day-copy">
          <p>
            {tree.title}
            {week && " / " + week.title}
          </p>
          <h1>{w("Today", "امروز")}</h1>
          <h2 ref={taskHeading} tabIndex={-1}>
            {next?.title ??
              w(
                "No open tasks today in this week.",
                "در این هفته برای امروز کار بازی ندارید.",
              )}
          </h2>
          {next && (
            <button
              className="ink-button"
              ref={actionButton}
              aria-disabled={busy}
              aria-label={w("Mark complete: ", "ثبت تکمیل: ") + next.title}
              onClick={() =>
                void write(async () => {
                  if (!(await dailyPlanApi.complete(next.id)).success)
                    throw Error();
                  followCompletion.current = document.activeElement === actionButton.current;
                  setCompleted(ids => [...ids, next.id]);
                  setAnnouncement(w("Completed: ", "تکمیل شد: ") + next.title);
                })
              }
            >
              {busy
                ? w("Saving…", "در حال ثبت…")
                : w("Mark complete", "ثبت تکمیل")}
            </button>
          )}
          <span className="sr-only" role="status" aria-atomic="true">{announcement}</span>
          {error && !form && <p role="alert">{failure}</p>}
        </div>
      </section>
      <section className="week-list">
        <header>
          <h2>{w("Week plan", "برنامهٔ هفته")}</h2>
          {week && (
            <select
              aria-label={w("Week", "هفته")}
              value={week.id}
              onChange={(e) => selectWeek(e.target.value)}
            >
              {weeks.map((v) => (
                <option key={v.id} value={v.id}>
                  {v.title}
                </option>
              ))}
            </select>
          )}
        </header>
        {week && (
          <>
            <button
              onClick={() =>
                open({ kind: "day", parent: week.id, title: "", due: today })
              }
            >
              {w("Add daily plan", "افزودن برنامهٔ روزانه")}
            </button>
            <ul>
              {rows.map((d) => (
                <li key={d.id}>
                  <time dateTime={d.dueDate}>
                    {format(d.dueDate, { month: "short", day: "numeric" })}
                  </time>
                  <div>
                    <strong>{d.title}</strong>
                    <small>
                      {d.isCompleted || completed.includes(d.id)
                        ? w("Completed", "تکمیل‌شده")
                        : d.dueDate.slice(0, 10) < today
                          ? w("Overdue", "عقب‌افتاده")
                          : d.dueDate.slice(0, 10) === today
                            ? w("Today", "امروز")
                            : w("Upcoming", "آینده")}
                    </small>
                  </div>
                  <button
                    aria-label={w("Edit ", "ویرایش ") + d.title}
                    onClick={() =>
                      open({
                        kind: "day",
                        parent: week.id,
                        title: d.title,
                        due: d.dueDate.slice(0, 10),
                        day: d,
                      })
                    }
                  >
                    {w("Edit", "ویرایش")}
                  </button>
                </li>
              ))}
            </ul>
          </>
        )}
        {parent ? (
          <div className="month-tools">
            <label>
              {w("Month", "ماه")}
              <select
                value={parent.id}
                onChange={(e) => setMonth(e.target.value)}
              >
                {months.map((m) => (
                  <option key={m.id} value={m.id}>
                    {m.title}
                  </option>
                ))}
              </select>
            </label>
            <button
              onClick={() =>
                open({ kind: "week", parent: parent.id, title: "", due: today })
              }
            >
              {w("Add week", "افزودن هفته")}
            </button>
          </div>
        ) : (
          <Link href={"/goals/" + goal + "/tree"}>
            {w("Plan a month in the goal tree", "ثبت ماه در درخت هدف")}
          </Link>
        )}
      </section>
      <dialog
        ref={dialog}
        aria-labelledby="form-title"
        onCancel={(e) => {
          e.preventDefault();
          if (!busy) close();
        }}
      >
        {form && (
          <form
            onSubmit={(e) => {
              e.preventDefault();
              save();
            }}
          >
            <h2 id="form-title">
              {form.kind === "week"
                ? w("New week", "هفتهٔ جدید")
                : form.day
                  ? w("Edit day", "ویرایش روز")
                  : w("New day", "روز جدید")}
            </h2>
            <p>{form.kind === "week" ? parent?.title : week?.title}</p>
            <label>
              {w("Title", "عنوان")}
              <input
                autoFocus
                required
                value={form.title}
                onChange={(e) => setForm({ ...form, title: e.target.value })}
              />
            </label>
            <fieldset>
              <legend>{w("Due date", "موعد")}</legend>
              <DatePicker
                value={form.due}
                onChange={(due) => setForm({ ...form, due })}
              />
            </fieldset>
            {uncertain ? <p role="alert">{w(
              "The save outcome is unknown. Review the plan list, then reopen Add to see your draft.",
              "نتیجهٔ ذخیره مشخص نیست. برنامه‌ها را بررسی کنید و سپس برای دیدن پیش‌نویس، افزودن را باز کنید."
            )}</p> : error && <p role="alert">{failure}</p>}
            {uncertain && error && !busy && <small>{w("Your draft is kept for review.", "پیش‌نویس برای بررسی نگه داشته شده است.")}</small>}
            {uncertain && reviewed && <div>
              <p>{w("This is your original draft. Creating a separate entry may duplicate a plan that was already saved.", "این پیش‌نویس اولیه است. ایجاد یک برنامهٔ جداگانه ممکن است برنامه‌ای را که قبلاً ذخیره شده تکرار کند.")}</p>
              <button type="button" onClick={() => { setUncertain(false); setReviewed(false); setError(false); }}>
                {w("Prepare separate entry", "آماده‌سازی برنامهٔ جداگانه")}
              </button>
              <button type="button" onClick={() => { sessionStorage.removeItem(draftKey(form)); close(false); }}>
                {w("Discard draft", "کنار گذاشتن پیش‌نویس")}
              </button>
            </div>}
            {uncertain && <button ref={reviewButton} type="button" aria-disabled={busy} onClick={reviewPlans}>
              {w("Review plans", "بررسی برنامه‌ها")}
            </button>}
            <button
              disabled={uncertain || busy || !form.title.trim()}
              className="ink-button"
            >
              {busy ? w("Saving…", "در حال ثبت…") : w("Save", "ذخیره")}
            </button>{" "}
            <button type="button" disabled={busy} onClick={() => close()}>
              {w("Cancel", "انصراف")}
            </button>
          </form>
        )}
      </dialog>
    </>
  );
}
