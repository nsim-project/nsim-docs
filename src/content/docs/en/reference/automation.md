---
title: Automation Triggers and Actions
description: Automation templates, triggers, action cards, SIM selection rules, eSIM switching, unattended safeguards, and run history.
sidebar:
  order: 9
---

Each automation consists of one trigger (**When** …) and a sequence of action cards executed in order. Click any parameter on a card to edit it inline. For creation steps, see [Create an Automation](/en/guides/system/automation/).

## List

Each row shows the automation name, trigger summary (scheduled automations also show the next run time in server time, e.g., **Next 12/1 18:00**), and an enable switch. Click a row to open the editor. Automations whose most recent run failed display **Last run failed**. Disabling an automation takes effect immediately and prevents all triggers from running it.

## Unattended Safeguards

Because automations often run unattended on live SIM cards and may incur carrier charges, nSIM enforces the following built-in safeguards:

| Safeguard | Rule |
| --- | --- |
| Failure alerts | nSIM tries to send **Automation Failures** to channels subscribed to that category. **Automation** is a separate subscription |
| Retries | Retryable scheduled and fixed-interval failures retry every 6 hours up to 12 times. Retries stop on success and cycles do not overlap. Uncertain billing, manual takeover, or trouble switching back pauses affected retries |
| Single concurrent run | If an automation is already running, new triggers are skipped; clicking **Run Now** reports that it is already running |
| Hourly run cap | If ten automatic runs occurred in the previous hour, the next automatic trigger disables the automation and attempts a failure notification. Manual runs do not count |
| 1-hour minimum for billed actions | Automations that send SMS, place calls, send USSD, use data, switch eSIM profiles, or switch IP cannot be saved with a scheduled or fixed interval shorter than 1 hour |
| Cross-SIM loop prevention | **SMS Received** triggers ignore incoming messages whose sender matches the phone number of any SIM managed by nSIM |
| Device event debounce | The same event on the same device triggers at most once every 10 minutes |

## Templates

Selecting a template creates a prefilled set of action cards that you can adjust and assign to a SIM before saving:

| Template | Default Trigger | Preset Actions |
| --- | --- | --- |
| **SMS Keep-Alive** | Every 60 days | Send SMS → Send Notification (fill in the recipient number) |
| **Data Keep-Alive** | Every 60 days | Use 1 MB of data → Send Notification (choose a SIM and save) |
| **Scheduled IP Rotation** | Every 1 hour | Switch IP (IP rotation already sends its own notification on success) |
| **Check Balance & Notify** | Run Manually | Send USSD → Send USSD Reply notification (fill in your carrier's USSD code) |
| **Low Balance Alert** | Daily at 9:00 | Send USSD → Extract number → Notify if below 10 (adjust USSD code, extraction rule, and threshold for your carrier's reply) |
| **IMS Deregistration Alert** | IMS Deregistered | Send Notification |
| **Device Offline Alert** | Device Offline | Send Notification (repeated disconnects within 10 minutes notify only once and are not retracted on recovery) |

Incoming SMS and verification codes are pushed through your notification channels automatically — you do not need an automation for them. For conditional routing, see [Forward SMS to Other Channels](/en/guides/sms/forward-sms/).

## Triggers

Click the **When** row at the top of the editor to configure the trigger:

| Trigger | Parameters | Details |
| --- | --- | --- |
| **Scheduled** | Daily, weekly, monthly, or every few months plus a time, or **Custom Cron** | Uses server time and previews **Next 3 Runs**. Cron uses five fields (minute, hour, day, month, weekday). One missed run is made up 5 minutes after startup |
| **Repeat Every** | Count + **Days** / **Hours** | Counts from the last success, qualifying activity, or timer reset. Makes up one missed run after downtime and skips if already running |
| **SMS Received** | **From Number**, **Contains Text**, **SIM** | All specified conditions must match. Numbers use substring matching and text supports regular expressions. **Reset Timer** requires **From Number** |
| **Device Event** | **Device**, **Events** (**Device Offline**, **Device Back Online**, **IMS Deregistered**, **IMS Registered Again**, etc.) | Leaving empty matches all devices or events. The same event on the same device fires at most once every 10 minutes |
| **Run Manually** | None | Runs only when you click **Run Now** or send `/run <name-or-id>` to a bot |

The **Custom Cron** preview distinguishes syntax errors from expressions with no run in the next two years. Saving also requires at least one run within five years and at least one hour between runs with billed actions.

Automations triggered by **SMS Received** or **Device Event** cannot include **Switch eSIM**, preventing high-frequency external events from repeatedly switching profiles.

## Deferral and Timer Resets

**Defer When SIM Was Used** applies only to fixed intervals. Monitor the same SIM you explicitly select for the actions. Before a due run or retry, nSIM checks this cycle’s activity. A qualifying event skips this run and adds one interval to the event time. Expired activity cannot push a run into the future. The list may show an estimate first. **Deferred** in run history confirms the change.

| Setting | What counts |
| --- | --- |
| **Qualifying Activity** | Choose at least one. Outbound SMS must succeed. When delivery tracking is available, nSIM checks individual segments and the overall result. Outbound calls must connect and last longer than zero seconds |
| **International Only (Recommended)** | Default. Counts only international numbers known to be outside the SIM’s home country |
| **Allowlisted Numbers Only** | Only listed long numbers |
| **Any Country (Use With Caution)** | Free on-network or bundled activity may count |
| **Additional Excluded Numbers** | Exclude specific numbers as well. Every mode excludes the SIM’s own number, short codes under 7 digits, alphanumeric IDs, known service numbers, and identifiable toll-free long numbers |
| **Send Notification When Deferred** | On by default. Confirms the schedule change, without verifying billing or renewal |

**A reset clears pending retries.** Use **Reset Timer** on any fixed interval, even with deferral off. It defaults to now. On the first reset, you can enter an earlier activity time in this cycle. If a start time exists, choose a later time. Future times are invalid. Notes can contain up to 500 characters.

## Actions

Keep at least one action when saving. Click **Add Action** to browse by category or search. Use **⋯** to move an action up or down, duplicate it, or delete it. On desktop, drag to reorder.

| Category | Action | Details |
| --- | --- | --- |
| **SMS & Calls** | **Send SMS** | Sent messages appear on the **SMS** page; 30 s timeout. If the message text is empty (including after variable substitution), the step fails without sending |
| | **Place Call** | Places a real call over VoWiFi and holds it for the configured duration; incurs call charges |
| | **Send USSD** | Suitable for single-screen queries such as `*100#`. Interactive menus are closed automatically and any received text is kept. Outputs variable **USSD Reply** |
| **Network** | **Use Data** | Downloads the specified amount over the SIM's mobile data (up to 100 MB, 5-minute timeout) |
| | **Switch IP** | Same as manual IP rotation. If the device is on a call, rechecks every 60 s up to 5 times, then fails without rotating. Outputs variables **New IP** and **Previous IP** |
| **Wait** | **Wait** | Maximum 1 hour; use a **Scheduled** trigger for longer intervals |
| | **Wait for SMS Reply** | Listens only for SMS received on that SIM from the specified number. If **From Number** is empty, defaults to the recipient of the previous **Send SMS** step (required if no earlier **Send SMS** exists). Outputs variable **Reply** |
| **Process** | **Extract Text** | Supports **Verification Code**, **Number**, or a **Custom Rule** (regex), with a custom output variable name. By default, no match ends the run as **Succeeded**; under **Advanced**, you can change this to **Continue with empty result** or **Fail** |
| | **Set Variable** | Defines or updates a variable for later steps |
| **Logic** | **If** | Choose **Stop** (counts as **Succeeded**) or **Fail** when the condition is not met |
| **Notifications** | **Send Notification** | Sends to channels that have **Automation** enabled under **Notification Content**. Fails if no channel is available or all deliveries fail |
| **Process** | **Reset Timer** | Clears pending retries and resets another fixed-interval automation. SMS triggers must specify a sender |
| **eSIM** | **Switch eSIM** | See below |

Wait-for-reply actions default to a 2-minute timeout (maximum 30 minutes).

### Which SIM Each Action Uses

Actions that operate on a SIM (**Send SMS**, **Place Call**, **Send USSD**, **Use Data**, **Switch IP**, **Wait for SMS Reply**) each select a SIM directly on the card:

- With an **SMS Received** trigger, cards default to the SIM that received the message.
- Otherwise, each new card inherits the SIM chosen by the previous SIM-based action.
- If none is set, the card shows **Choose SIM** and must be filled in before saving.

Switching interrupts calls, data, proxies and VoWiFi. Roaming fees may apply. If a step fails, the final switch may never run. Only some existing tasks offer automatic switch-back. Check the active profile after a failure.

### Switch eSIM

Specify the device holding the eUICC and the target profile. Available only with **Run Manually**, **Scheduled**, and **Repeat Every** triggers. After switching, the device **stays on the new profile and does not switch back automatically**. The previous ICCID is stored in the **Previous Profile** variable — add another **Switch eSIM** step at the end if you want to switch back.

:::caution
Switching an eSIM profile typically takes from a few seconds up to two minutes. Calls, mobile data, proxies, and VoWiFi on that device are interrupted during the switch.
:::

- If the target device is on a call or already switching eSIM profiles, nSIM rechecks every 60 s up to 5 times; if still busy, the step fails without switching.
- The step fails if the profile is not on that device or does not become active within 2 minutes. If a later step fails, the **Automation Failures** notification notes which profile is currently active.
- If the target profile is already active, the step is skipped and marked complete.

### Variables

In text fields, click **Variable** to insert values produced by the trigger or earlier steps; missing values expand to an empty string at runtime. When using **Edit as JSON**, variables are written in `{{sms_sender}}` syntax.

| Trigger | Available Variables |
| --- | --- |
| **SMS Received** | **Sender**, **SMS Text**, **Receiving SIM ICCID**, **Receiving Device** |
| **Device Event** | **Device**, **Event**, **Reason** |

## Editor Actions

| Action | Details |
| --- | --- |
| **Reset Timer** | Change the starting time used to calculate the next fixed-interval run |
| **Run Now** | Executes all actions of the saved version for real; may incur charges and cannot be undone. Opens the run timeline immediately |
| **Test Run** | Simulates the saved version with no charges and no run history record; **Wait** steps do not actually wait |
| Read-only flowchart | The editor and inspector display **Draft Flow** or **Current Script Flow**; if the script changed since a past run, the view clearly indicates it shows current steps only |
| **Replay with Synthetic SMS** | Replays the saved version offline with fictional SMS and reply samples, highlighting the path taken on the matching version’s flowchart and **Step Trace**; never contacts hardware, sends SMS, dials, switches SIMs, or saves samples/results (API requires `automation:read`) |
| **Version History** | Automatically archives every save, keeping the last 20 versions; any version can be restored |
| **Edit as JSON** | Edits the raw actions array directly — useful for bulk edits or advanced JSON fields |
| **Delete Automation** | Permanently deletes the automation and cannot be undone |

Both **Run Now** and **Test Run** execute the saved version; if you have unsaved edits, nSIM prompts you to save first.

## Run History

Click **Recent Runs** in the editor to view the last 50 runs. Open any run to inspect its step-by-step timeline and **Execution Log**.

| Status | Meaning |
| --- | --- |
| **Queued** | Waiting to start |
| **Running** | Currently executing |
| **Waiting for Reply** | Paused at a **Wait for SMS Reply** step |
| **Succeeded** | All steps finished, or ended cleanly because a condition was not met / no text was extracted |
| **Deferred by Outbound SMS**, **Deferred by Outbound Call**, **Manual Timer Reset**, **Automated Timer Reset** | The reason identifies the new starting point. **Deferred** appears when the reason is unknown |
| **Failed** | A step encountered an error (shows the failing step and reason) and triggered an **Automation Failures** notification |
| **Canceled** | Canceled manually |

When nSIM restarts while a run is paused at **Waiting for Reply**, the run resumes waiting under its original reply deadline if its saved wait state is valid, the automation remains enabled, and no unconfirmed billed step or incomplete SIM switch blocks safe recovery; otherwise the interruption reason is recorded and the run is marked **Failed**. Recoverable retries in the same cycle retain accepted steps and the original reply deadline, checking replies on the original SIM first. If the outcome is uncertain, check the failed step and SIM switch result before sending again. History cleanup preserves the latest valid deferral time.

Run history is kept for 30 days by default and can be adjusted under **Settings › Data & Backup › Data Retention**. SMS, calls, USSD, and SIM switches triggered by automations are recorded in the audit log — see [Diagnostics](/en/reference/diagnostics/#audit). Managing automations via the API requires `automation:write`, and offline replay diagnostics require `automation:read`; see [API Scopes](/en/reference/api-scopes/).

Device-scoped keys also check the SIMs and devices involved in each action and any other automation referenced by **Reset Timer**.
