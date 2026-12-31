/* Exact local model only. Keep existing instructions and permissions. */
export default {
  id: "local.tool-availability",
  async setup(ctx) {
    await ctx.session.hook("http.request", async e => {
      if (e.kind !== "primary" || e.agent !== "build" ||
          e.model?.providerID !== "localqwen" ||
          e.model.id !== "Qwen4-35B-A3B-Uncensored-AD-IQ4_XS") return
      const req = e.request
      if (req.method !== "POST" || req.url !== "http://127.0.0.1:18764/v1/chat/completions") return
      try {
        const b = await req.clone().json()
        if (b.model !== e.model.id || !Array.isArray(b.messages) ||
            (b.tools != null && !Array.isArray(b.tools)) ||
            b.functions != null) return
        const m = b.messages.find(x => x.role === "system" && typeof x.content === "string")
        // Keep the reusable system prefix constant for tool-enabled Build turns.
        if (!m || m.content.includes("Retry guard:") || m.content.includes("Local evidence:") || m.content.includes("Text-only request:")) return
        m.content += b.tools?.length ?
          "\n\nLocal evidence: supplied report counts are the report. Answer from supplied facts. For added file data read only the requested project files, using relative paths first. Reuse unchanged results within a turn. Respect refresh requests. For a denied operation stop and report the block. A test passes only with a successful result. Never simulate tools or claim unverified work." :
          "\n\nText-only request: no tools, files, terminal or external access are available. Answer directly using the supplied facts. For advice give a general recommendation. If inspection is needed, say it is unavailable. Never output tool calls, invented results or pretend to run commands."
        const headers = new Headers(req.headers)
        headers.delete("content-length")
        e.request = new Request(req, {headers, body: JSON.stringify(b)})
      } catch { /* Leave unknown request formats unchanged. */ }
    }, {providerID: "localqwen"})
  }
}
