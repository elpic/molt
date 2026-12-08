import { Plugin } from "@opencode/plugin"

// The server part is deliberately empty. A skill activating already emits
// `session.skill.activated` on the event stream, so the TUI part can show the
// notice without a hook. This part exists so the directory is discovered as a
// plugin and its `tui` part loads with it.
export default Plugin.define({
  id: "molt.status",
  setup() {},
})
