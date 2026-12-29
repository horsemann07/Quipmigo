# User guide

**Applies to Quipmigo V2.1.0 with the task/review hotfix.** For installing or updating without Git or Python, see the [Installation guide](INSTALLATION.md). For developers see [Development](DEVELOPMENT.md).

## Dashboard and tray

The Overview displays pending/completed/overdue tasks, water logged today,
four reminder statuses and the available actions. The application stays in
the system tray when its dashboard is hidden. Double-click its tray icon to
open the dashboard. Hover shows reminder status where supported; right-click
offers shortcuts. Use Exit Quipmigo to stop the application, not merely hide it.

## Tasks and projects

1. Open **Tasks** or use Ctrl+Alt+T (default configurable shortcut).
2. Choose **Open tasks**, **By project** or **Completed**. Open and project views hide completed tasks. Add a project using + Project;
   Manage supports rename and removal. Removing a project moves its tasks to
   Unassigned rather than deleting those tasks.
3. Add or edit the task description, optional due date, priority and status.
   The date picker highlights today and visibly fades past dates; past dates
   remain selectable.
4. Select a row before choosing Edit / move, Complete or Archive. The blue
   full-row highlight and selected-task footer identify the selected task. A completed task moves to Completed; use Reopen task to return it to the open list.
5. Search by task or project name. Filter by priority/status; expand Filters
   for sort, due date, archived and today's selected tasks. Clear resets filters.
6. Choose Plan today to select up to 3 or 5 tasks. Archiving hides items from the
   ordinary active view; use the Archived filter to restore them.

| Deadline | Eligible for reminder? |
|---|---|
| Overdue | Yes |
| Today | Yes |
| Tomorrow through +3 calendar days | Yes |
| Later, no due date, completed or archived | No |

The morning plan displays relevant deadlines; separate deadline notifications
may appear for newly eligible tasks. A task/due-date pair is not repeatedly
announced on the same local date. Dismissing an alert does not finish a task.

## Optional task notes

When adding or editing a task, enable **Add notes (optional)** to enter up to 3,000 characters. Write plain text or Markdown and switch to **Preview** to see formatting. Unchecking and saving removes the notes. Notes are stored locally with the task and included in task search. Double-click a task in morning planning or today’s unsaved evening review to edit it. Historical saved evening reviews stay read-only. The separate Notes sidebar page is reserved for future work.

## Reminders

The Reminders sidebar page includes live status, hydration logging, break timers and daily schedule. The Overview cards stay synchronized with it. Preview and Stop are on the Character page.

| Reminder | Default | Scheduling |
|---|---|---|
| Morning planning | 10:00 AM | First qualifying selected session event, no earlier than configured time |
| Water | 30 active minutes | Accumulates active use; pauses during inactivity/lock |
| Walking and stretching | 60 continuous active minutes | Resets after prolonged inactivity or lock |
| Evening review | 7:00 PM | Selected end-of-session events at/after threshold |
| Deadline | Due within 3 days or overdue | Morning summary and deduplicated standalone alert |

Use Reminders → Break timers for intervals, serving amount and snooze duration.
Overview Pause and Reset timer affect individual interval reminders. Movement is
estimated from Windows input-idle duration, not actual walking or posture.

### Daily schedule

| Morning options (display order) | Default | Evening options (display order) | Default |
|---|:---:|---|:---:|
| Time reached while active | Off | Time reached while active | Off |
| App starts / Windows sign-in | On | Lock screen | On |
| Screen unlocks | On | Sign out | On |
| Laptop resumes from sleep | On | Shutdown / restart | On |

Set the hour and minute using the clock controls. Selected conditions are OR
alternatives, not a requirement to meet all of them. A qualifying morning
start/unlock/resume earlier than the threshold arms the reminder for the same
day. If no condition is selected, no new automatic daily review/plan is
scheduled through that list. Time reached while active independently allows a reminder
after the selected time while the user is active.

Evening sign-in, unlock and resume options were removed in the consolidated
patch. Older settings retain supported choices; if only obsolete conditions
were selected, choose a new condition. Previously stored review records are retained, but only the current local day can trigger an automatic review. An unlock can reveal a previously queued review for the same day, but it does not itself create one.

**Windows lock and logout:** Normal Win+L is not intercepted or delayed.
Normal sign-out/shutdown may end the session before a popup can be displayed.
If Quipmigo receives and saves the qualifying OS event, the review is queued for
the next available session on the same local date. Use Review & lock to review before requesting a
lock, and Review now before manually signing out or shutting down.

### Responses

- **Done** acknowledges a break; scheduled water Done records one serving.
  Morning opens a task planner; review completion requires saving the review.
- **Snooze** retries after the configured interval (5 minutes by default;
  active-time for break timers).
- **Dismiss / Skip today** ends or skips the relevant reminder without
  completing tasks. A saved/skipped daily reminder is not repeatedly presented
  for that date.
- **Next lock/shutdown** persistently defers an evening review. The next observed
  lock/sign-out/shutdown on that same day re-arms it; it is not a periodic retry.
- **Evening review** lists only the tasks selected in that day’s plan (including completed priorities). No plan means an empty review; saving it prevents further automatic reviews that day. Add to today’s plan explicitly selects a new unfinished task within the plan limit. Unselected backlog tasks stay unchanged. Evening review never auto-dismisses. Review & lock offers save, snooze,
  defer or cancel the lock.
- Manual animation previews consume dialogue choices, but do not alter
  scheduled timer records or hydration totals unless you explicitly choose the actual water logging button.

## Water tracker

Set **Amount per Done** in Reminders → Break timers (default 250 mL; configurable
1–2,000 mL). It is the amount you choose to record, not a recommendation.
Every scheduled water Done records the amount captured when the reminder began
once, handling duplicate callbacks. Use Log water to add a serving manually and Undo to remove the
latest entry for the current day. Preview Done, Snooze, Dismiss and timeout do not
log intake. The explicit actual water log button in a water preview records intake. Whole-litre milestones trigger an optional four-second celebration; turn it off under Reminders → Break timers.

| Confirmed 250 mL servings (example) | Cumulative total |
|---:|---:|
| 1 | 250 mL / 0.25 L |
| 2 | 500 mL / 0.50 L |
| 3 | 750 mL / 0.75 L |
| 4 | 1,000 mL / 1 L |

Totals reset visually on a new local date, retain historical records, and
survive restart. The bottle graphic uses a 1 L repeating visual scale; it is
not a fixed daily goal. Evening review shows the total for the review date.

## Personalization

| Setting | Default / range |
|---|---|
| Theme | Dark, or warm Cream via Light |
| Water interval | 30 min; 1–180 min |
| Movement interval | 60 min; 1–240 min |
| Snooze | 5 min; 1–30 min |
| Auto-dismiss | 10 sec; 0–30 sec (0 waits for manual response); evening excluded |
| Quick task shortcut | Ctrl+Alt+T; supported modifier/key combinations |
| Animations | Shuffle or one of 13 skills; half/normal/double speed |
| Comedy | English + Hinglish; English or Hinglish; mixed/playful/savage |
| Display | Under cursor, primary or selected monitor |
| DND / fullscreen | DND off; fullscreen suppression on |
| Start at Windows sign-in | Optional, enabled in General |

## Character and comedy

Under Character, select Shuffle (default) or a specific entrance and
preview it. The thirteen signature entrances are:

| Skill | Skill |
|---|---|
| Web swing left to right | Web swing right to left |
| Upside-down web descent | Superhero drop |
| Left-edge crawl | Right-edge crawl |
| Web zip | Double-web slingshot |
| Running backflip | Screen-edge peek |
| Ceiling crawl | Run and slide |
| Acrobatics | |

The current generated 3D model has 37 articulated joints. Entrance, dialogue,
reaction and exit animations are selected as compatible sequences. The
character overlay is intended to be click-through; reminder controls are
interactive in a separate native popup. Stop performance ends the experience.
See the [Performance Lab](../playground/Spider-Man-Cinematic.html) for
historical local animation previews.

The 1,040 active dialogue entries include the original 500 supplied one-liners, 500 additional dialogues and 40
response reactions. The source categories are water, walking, stretching,
morning, pending tasks, procrastination, deadlines, corporate life,
programming and random roasts. The final five of those ten main
categories support manual entertainment, not independent automatic monitoring
triggers. Under Character, tick English and/or Hinglish, and Jokes / playful and/or Roast / savage. Select all enables both options in either group. At least one option stays selected. When both humour types are selected, enable Smart Mix for varied styles, tones and languages or disable it for regular Mixed Comedy. Existing saved modes are preserved. The desktop rotates eligible choices before reuse and persists
recent IDs across restarts; narrower language/humour pools and response pools
may repeat sooner. The same chosen ID is passed to the renderer and fallback.
Use the [offline Comedy Lab](../playground/Comedy-Lab.html) for reviewing the
dialogue bank. Original source and documented wording changes are under
`assets/comedy/`. Manual previews consume dialogue selections but do not
record hydration or alter reminder timers.

## Local data and backup

Data lives under `%LOCALAPPDATA%\Quipmigo`, outside the source repository. The
SQLite database contains tasks, projects, plans, review/deferral and water
history. Settings and comedy history are stored separately in local files.
Copying source between laptops does not transfer these records. The first normal launch after renaming can import the previous DexMate tasks, settings and comedy history if the new data directory does not yet exist. Exit the old application and disable its sign-in startup first. The original folder remains intact; if both folders exist they are not merged. See [Installation](INSTALLATION.md).

Create a database backup using a new filename:

```powershell
.\scripts\run.cmd --backup "$env:USERPROFILE\Documents\Quipmigo-backup.sqlite3"
```

Do not overwrite the live database. Keep backup files private; Quipmigo does
not encrypt them. Before manually copying settings or database files, exit
Quipmigo. See [Security](../SECURITY.md) and [Troubleshooting](TROUBLESHOOTING.md).
