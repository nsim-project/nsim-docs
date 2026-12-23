---
title: Why VoWiFi Cares Where You Connect From
description: Carriers check the source IP and declared country of VoWiFi connections; how nSIM picks an egress per SIM, and how it pauses and recovers when no egress is available.
sidebar:
  order: 3
---

When you enable Wi-Fi calling on a phone at home, your SIM card and home broadband are usually in the same country, so geo-restrictions rarely get in the way. Managing an overseas SIM on nSIM is different: if you plug a UK SIM into a home NAS in another country and connect straight to the UK carrier's VoWiFi gateway over local broadband, the carrier will often refuse the connection.

## What Carriers Check

VoWiFi first establishes an encrypted tunnel to the carrier's access gateway (ePDG). Carriers typically check your location in two places:

- **Source IP**: Many carriers restrict their ePDG to domestic or approved regional IPs. Connecting directly from abroad can prevent the tunnel from establishing or cause registration to be rejected afterward.
- **Declared country**: During registration and calling, the device reports which country it is in. If the declared country does not match the actual source IP, the carrier may deny service.

For that reason, the most reliable way to run a UK SIM is through a proxy node exiting in the UK. nSIM calls this exit path the **egress**, and the proxy server providing it a **node** (rented or self-hosted by you). Carriers vary in strictness — some allow direct cross-border connections while others strictly verify the source country.

## A Node's Country Is Measured, Not Read from Its Name

nSIM determines a node's country by testing its actual exit IP against public geolocation services, ignoring whatever country name or flag emoji is in the node label. A node labeled "Germany" that actually exits in the United States is grouped under the United States.

This matters because nSIM reports the node's country to the carrier during registration — a mismatch between the real exit IP and the declared country is much harder to troubleshoot than a plain connection error.

Because the VoWiFi tunnel runs over UDP, the node must support UDP forwarding. TCP-only HTTP proxies cannot serve as egress nodes.

## How Each SIM's Egress Is Chosen

nSIM resolves a SIM's egress across three layers, with higher layers overriding lower ones:

1. **Per SIM**: Applies only to this SIM, stored by ICCID so it stays intact across modem swaps or eSIM profile switches.
2. **Per country**: Applies to all SIMs whose home country matches that country.
3. **Auto**: The default rule — uses the node group for the SIM's home country, picking healthy nodes automatically and keeping the connection stable. If the SIM's home country matches the host's **Region**, it connects directly over the host network instead (see [Local Direct](#local-direct) below).

At the SIM or country layer, you can choose **Auto**, borrow another country's node group (**Nodes in another country**, or **Nodes in a chosen country** for a local SIM), pin a **Specific node**, or use **Direct**.

Here, "home country" means the country of the carrier operating voice services for the SIM — usually the SIM's own country, though some wholesale or MVNO SIMs follow the underlying host carrier's country.

When borrowing nodes from another country, nSIM also declares that exit country to the carrier. When set to **Direct**, nSIM still declares the SIM's home country while connecting from the host's IP — so **Direct** is suited only when the SIM and host are in the same country or when you know the carrier allows cross-border connections.

## Local Direct

When a SIM's home country matches the host's **Region**, **Auto** connects straight over the host's own network and displays **Auto · Local direct** — even if you have imported nodes in that country. Because the host is already in the SIM's home country, the source IP and declared country match naturally, and routing through an extra proxy node would only add another point of failure.

Two conditions must hold for local direct to work as intended:

- You have confirmed **Region** during first-time setup or under **Settings › Managed Devices**. If **Region** is unset, nSIM does not know where the host is and still looks for nodes in the SIM's home country.
- Your host's default internet route actually exits locally. If your router runs a global VPN or routes host traffic abroad, your source IP will not match the declared country — in that case, switch that SIM or country to **Nodes in a chosen country** or **Specific node**.

Changing **Region** does not interrupt an active VoWiFi connection; the UI only flags **Reconnect required**.

## When No Egress Is Available, nSIM Pauses Instead of Guessing

If no valid egress is available, nSIM refuses to force VoWiFi up — it will not silently fall back to Direct, switch to another country, or turn on the cellular radio. All of the following count as having no available egress:

- The target country has no enabled, usable nodes.
- All nodes in the target country are marked **Unavailable**, or the pinned node is marked **Unavailable**.
- The pinned node was deleted, disabled, or has not yet had its exit country detected.
- nSIM cannot identify the SIM's home country.
- The target node requires the proxy kernel, which has not been installed yet.

Avoiding silent fallbacks protects against side effects: an overseas direct attempt can be rejected, switching countries alters the declared location, and turning on the cellular radio could trigger roaming charges.

When all nodes in the target country (or the pinned node) are unavailable, nSIM pauses at the egress stage waiting for recovery — showing `"Nodes in <country> are unavailable, waiting for recovery"` or `"Pinned node is unavailable, waiting for recovery"` — without repeatedly polling the SIM or card reader, and with the cellular radio still off. Meanwhile, nSIM probes unavailable nodes automatically every 5 minutes. As soon as a node recovers, or you adjust the egress rule or add working nodes, waiting SIMs wake up and establish VoWiFi automatically without a manual restart.

**A working exit does not guarantee registration.** A pending retry means registration is still recovering. nSIM lists carrier restrictions separately and excludes those SIMs from the count of SIMs missing nodes. Adding nodes cannot lift a carrier restriction.

## Changing Egress Does Not Drop Active Connections

Editing a SIM's or country's egress rule does not immediately tear down a running VoWiFi session. Instead, the UI marks it as **Reconnect required** and waits until you click **Reconnect** to rebuild over the new egress. Reconnecting briefly disconnects calls and SMS; if the new egress is unavailable at that moment, nSIM rejects the reconnect and leaves the existing session untouched.

## Related Pages

- [Set Up VoWiFi Egress Nodes](/en/guides/proxy/vowifi-egress-nodes/)
- [Import a Node Subscription](/en/guides/proxy/import-subscription/)
- [Two Kinds of Proxy](/en/concepts/two-kinds-of-proxy/)
- [Three Ways to Make Calls](/en/concepts/call-types/)
