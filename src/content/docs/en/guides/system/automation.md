---
title: Create an Automation
description: Walk through creating, testing, and running a scheduled 60-day SMS keep-alive automation, including how to switch back when keeping an inactive eSIM alive.
sidebar:
  order: 4
---

Periodic SIM keep-alive texts for overseas or secondary numbers, scheduled IP rotation, and balance-check alerts can all run in the background under **Automation**. Each automation consists of a **trigger** at the top (**When …**, deciding when to run) followed by a sequence of **action cards**. This guide walks through the **SMS Keep-Alive** template; for all triggers and actions, see [Automation Triggers and Actions](/en/reference/automation/).

## Before You Begin

- The SIM you want to keep alive can send SMS (registered on a cellular network or connected via VoWiFi), and at least one notification channel is set up; see [Receive Notifications](/en/guides/system/notifications/).
- Check which activities your carrier counts. If it requires paid outbound usage, choose a destination that actually incurs a charge. A free balance inquiry may not count. SMS cannot renew a plan that requires a top-up or package purchase.

## Create from a Template

1. Open **Automation** and click **SMS Keep-Alive** under **Templates**. The editor pre-populates a flow: **When · Every 60 days**, followed by **Send SMS** and **Send Notification** cards.
2. If your carrier's inactivity window is shorter, click **When · Every 60 days** and lower the interval (for example, to 30 days). Automations containing billed actions such as sending SMS or placing calls cannot run more often than once per hour. The steps below keep the template's 60-day default.
3. Click the slots in the **Send SMS** card to fill in the details:
   - **Choose SIM**: select the SIM to keep alive.
   - **Number** and **Message**: enter the recipient number and SMS text.
4. If normal usage extends validity, expand **Defer When SIM Was Used** under **When**. Select the same SIM and qualifying outbound activity. The default is **International Only (Recommended)**. You can restrict numbers to an allowlist or accept any country. Bundled usage can cause false deferrals. See [Deferral and Timer Resets](/en/reference/automation/#deferral-and-timer-resets).
5. Enter a name and save.

The automation appears in your list with its schedule and next run time in the subtitle.

For example, select **Connected an Outbound Call** and make a qualifying call on day 40. On day 60, nSIM checks the call, skips the SMS, and counts 60 days from the call. The next run falls on day 100. The list shows the estimate and run history shows **Deferred** once confirmed. This doesn’t prove the carrier billed you.

If you used the SIM elsewhere, click **Reset Timer** in the editor and enter the activity time within this cycle. **Confirming clears pending retries.** Check **Next Run After Reset** first.

## Run a Test

Click the **⋯** menu at the top right of the editor and choose **Test Run**. The page displays each action that would execute and its simulated outcome.

**Test Run** previews the saved version without sending real SMS, incurring charges, or creating a run record — ideal for confirming the target SIM and parameters before going live.

## Run Immediately

:::caution
**Run Now** executes **every action for real** — the SMS is sent immediately, billed at your carrier's rate, and cannot be undone. Run **Test Run** first to verify everything looks right.
:::

If you do not want to wait 60 days and want to verify an actual run right away:

1. Click **Run Now** in the editor.
2. Click **Run** in the confirmation dialog. The page opens the timeline for this run.

## After It Runs

Once **1. Send SMS** and **2. Send Notification** finish in the timeline, your channel receives the keep-alive confirmation. The schedule repeats every 60 days unless qualifying activity defers it. Check **Recent Runs** in the editor for past results.

An ordinary scheduled failure can retry every 6 hours up to 12 times. If billing is uncertain, someone took over manually, or switching back failed, check **Recent Runs** and **Automation Failures** alerts. Verify the active SIM and completed steps before rerunning.

## Keeping an Inactive eSIM Profile Alive

:::caution
Switching interrupts calls, mobile data, and proxy connections. An explicit **Switch eSIM** action leaves the target SIM active unless you schedule another switch.
:::

For temporary use, select the target SIM and check **Switch to This SIM Before Running, Then Switch Back**. nSIM checks SIM ownership and device availability before switching back. If someone changed SIMs, the device is busy, or the outcome is unclear, follow the alert and check the active profile.

To control when both switches happen, add two explicit actions.

1. Add **Switch eSIM** as the first action to activate the profile you want to keep alive. This step automatically saves the previously active profile to the **Previous Profile** variable.
2. Add **Send SMS** (or **Use Data**) in the middle.
3. Add a final **Switch eSIM** card at the end; in the target profile input, click **Variable** and insert **Previous Profile** from step 1.

If an intermediate step fails before the switch-back step runs, nSIM notes the incomplete switch in the **Automation Failures** alert and shows a **Pending SIM Switches** reminder at the top of the **Automation** page. For full details, see [Switch eSIM](/en/reference/automation/#switch-esim).

## Next Steps

- **Data keep-alive**: if your carrier counts data activity, use the **Data Keep-Alive** template, which downloads 1 MB over the SIM's mobile data (requires **Mobile Data** to be enabled on that SIM).
- **Use variables in messages**: click **Variable** inside any SMS or notification text box to insert outputs from the trigger or earlier steps — such as **Sender** and **SMS Text** from an SMS trigger, or **New IP** after rotating an IP.
- **Delete or roll back**: open the **⋯** menu at the top right of the editor to click **Delete Automation** (**cannot be undone**). If you only want to undo accidental edits, use **Version History** in the same menu to restore any of the last 20 saved versions.
