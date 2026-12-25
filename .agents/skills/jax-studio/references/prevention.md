# Incident prevention and mobile LIVE

Use the [existing incident register](../../../../studio/history/incidents/README.md). Search by action, asset and symptom with `python studio/issues.py find TERM`. Check the evidence, then adapt the retest to this story. Historical records document their own cuts. Current owner decisions govern new work.

## Before building

Both pitches must show a physical shove at frame zero. Check who pushes Jax and why, how he recovers and why the other rival acts. Declare `logic.push_by` using a named actor who acts in beat one. Jax sees the cue in beat one. A valid actor index cannot prove that the written action makes sense.

In the existing preparation step, put `prevention` at the root of the [brief](../../../../studio/templates/original.example.json). Always cover BUG_040 on the opening and BUG_048 on a later visible payoff. Include BUG_049 for sabotage and BUG_050 for the reply. Map the [interaction samples](../../../../studio/automation/PIPELINE.md#2--prepare) to local contacts. Add relevant records for the actual risks. Select the named shots in `--critical`. The first preview may still be smaller. Keep the same five steps.

```json
"prevention": {
  "BUG_040": {"shot": "push", "test": "See shoulder contact before the tray tilts."},
  "BUG_044": {"shot": "reply", "test": "Jax reads the sender and comment on his own display."},
  "BUG_046": {"shot": "tap", "test": "Check the palm clears Follow after the tap."},
  "BUG_048": {"shot": "wide", "test": "Hide the digits and see the empty seat become a shared table."},
  "BUG_049": {"shot": "chair", "test": "See the rival pull the chair while Jax tries to sit."},
  "BUG_050": {"shot": "toast", "test": "Ben sees Jax raise the can, answers and Jax changes his grip."}
}
```

The names above illustrate one story. Use only incidents that apply beyond the four required entries. Check BUG_028–032 for acting, camera and sound. Use BUG_033–035 for scale, props, replay and screen lighting. Review BUG_036–039 for projection, audience understanding, camera paths and a short music source. Check BUG_040–048 for blocking, story logic and phone use. Search earlier records for the same action too.

## Phone shots

- Compare subscriber counts with the EP02 Studio dashboard, even for zero. Light the screen before a reaction. Establish who owns and sees each device.
- When broadcasting, use the [EP07 V2 mobile study](../../../../studio/history/ep07_v2/README.md) as a layout reference. Build an original TikTok-style portrait feed with full-height video, profile, audience, readable avatar, sender and comment, floating hearts and a lower input, gift and share row. Keep essential action and chat clear at phone size. Adapt content and coordinates for the new scene.
- Mark each LIVE shot with `"live_view":"host"` or `"live_view":"viewer"`, including custom assets. A host sees LIVE status. A viewer can choose Follow and see Following. Preserve state for that account across cuts. Include one critical shot per displayed role and BUG_044. Show the sender, send, alert, gaze and response using real in-world cues.
- Keep Follow separate from the series Subscribe ring and rising count. The viewer chooses after seeing value. Never stop Jax's activity to promote the channel.
- For every physical phone button tap, include its local offset in both `contacts` and `phone_taps`, add BUG_046 and make the shot critical. Declare contact and release samples where useful. The series overlay cursor is separate.
- For these taps the episode renderer implements `phone_tap(frame)` at the absolute preview frame. Return `{"bounds":[left,top,right,bottom],"tip":[x,y,gap]}` as ordinary numbers. Use the displayed control rectangle and the actual leading fingertip transformed to phone-local coordinates. Normalize x and y to screen width and height from top left. Measure signed depth from the glass in screen widths. Use the current device pose and active layout. Never substitute the target for the fingertip. A point outside the control or over 1% of screen width off the contact plane fails. Check again after moving a control.

## Review the evidence

Run the skill worksheet on the brief. Use the existing sightline helper on risky camera paths and include heads, props and forearms. Look at approach, impact, reaction and withdrawal on the Actions sheet. The tool measures declared taps and verifies that required samples exist. It cannot see an undeclared event, hidden gesture, unreadable face or implausible choice. Watch those beats and the final mix. Ignore harmless overlap.

In the existing preview notes record the observable result against each ID. The gate checks ID coverage. The director judges the findings. When a new failure appears, update the relevant record or use `python studio/issues.py open --help` and `resolve --help`. Save the cause, correction, prevention test and evidence. Run `python studio/check_library.py` to check the register and its index. Keep previously selected films unchanged.
