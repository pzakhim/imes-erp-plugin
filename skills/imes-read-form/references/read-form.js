// Chỉ đọc: tóm tắt form đang mở trên IMES. Không lưu, không đổi giá trị.
await (async () => {
  const f = window.cur_frm;
  if (!f || !location.pathname.includes(encodeURIComponent(f.docname))) return JSON.stringify({ error: "Chưa mở form, hoặc form chưa tải xong" });
  const layout = ["Section Break", "Column Break", "Tab Break", "HTML", "Button", "Heading"];
  const isTrue = (rule, doc) => {
    if (!rule) return false;
    try {
      if (rule.startsWith("eval:")) return !!frappe.utils.eval(rule.slice(5), { doc, parent: f.doc });
      const v = doc[rule];
      return Array.isArray(v) ? v.length > 0 : !!v;
    } catch (e) { return null; }
  };
  const empty = (v) => v === undefined || v === null || v === "" || (Array.isArray(v) && !v.length);
  const describe = (df, doc) => {
    const saved = { ...doc, __islocal: 0 };
    const now = !!df.reqd || isTrue(df.mandatory_depends_on, doc);
    const later = !now && isTrue(df.mandatory_depends_on, saved);
    const out = { label: __(df.label), field: df.fieldname, type: df.fieldtype };
    if (df.fieldtype === "Link") out.choose_from = df.options;
    if (df.fieldtype === "Select") out.choices = String(df.options || "").split("\n").filter(Boolean).slice(0, 25);
    if (now === null || later === null) out.required = "unknown";
    else if (now) out.required = "now";
    else if (later) out.required = "after_first_save";
    else if (df.mandatory_depends_on) out.required = "only_if: " + df.mandatory_depends_on;
    if (!df.fieldtype.startsWith("Table")) out.value = empty(doc[df.fieldname]) ? null : doc[df.fieldname];
    if (df.read_only) out.read_only = true;
    if (df.hidden) out.hidden = true;
    return out;
  };
  const wanted = (df) => !layout.includes(df.fieldtype) && (df.reqd || df.mandatory_depends_on);
  const fields = f.meta.fields.map((m) => f.fields_dict[m.fieldname]?.df || m).filter(wanted).map((df) => describe(df, f.doc));
  const tables = f.meta.fields.filter((m) => m.fieldtype.startsWith("Table")).map((t) => {
    const meta = frappe.get_meta(t.options);
    const rows = f.doc[t.fieldname] || [];
    if (!meta || !(t.reqd || rows.length)) return null;
    const cols = meta.fields.filter(wanted);
    return {
      table: __(t.label), rows: rows.length,
      values: rows.slice(0, 50).map((r) => Object.fromEntries(["idx", "item_code", "item_name", "qty", "uom", "rate", "amount", "warehouse", "schedule_date", "project", "item_tax_template"].filter((k) => !empty(r[k])).map((k) => [k, r[k]]))),
      columns: cols.map((df) => { const { value, ...rest } = describe(df, rows[0] || { __islocal: 1 }); return rest; }),
      missing_in_rows: rows.slice(0, 50).map((r) => ({ row: r.idx, missing: cols.filter((df) => (df.reqd || isTrue(df.mandatory_depends_on, r)) && empty(r[df.fieldname])).map((df) => __(df.label)) })).filter((r) => r.missing.length),
    };
  }).filter(Boolean);
  let approval = null;
  try {
    frappe.workflow.setup(f.doctype);
    const w = frappe.workflow.workflows[f.doctype];
    if (w) approval = { state: f.doc[w.workflow_state_field], actions_for_this_user: f.is_new() ? [] : (await frappe.workflow.get_transitions(f.doc)).map((t) => t.action + " -> " + t.next_state) };
  } catch (e) { approval = { error: "Không đọc được quy trình duyệt" }; }
  const allButtons = [...new Set([...$(f.page.wrapper).find(".page-head .dropdown-item, .page-head button")].map((b) => b.textContent.trim().split("\n")[0]).filter((t) => t && t.length < 60))];
  const inMenu = new Set(allButtons.filter((t) => t.includes(" > ")).flatMap((t) => t.split(" > ")));
  const common = ["Print", "Email", "Jump to field", "Links", "Duplicate", "Copy to Clipboard", "Reload", "Remind Me", "Undo", "Redo", "Customize", "Repeat", "Help"];
  const buttons = allButtons.filter((t) => t.includes(" > ") || (!inMenu.has(t) && !common.includes(t)));
  const filled = Object.fromEntries(f.meta.fields.map((m) => f.fields_dict[m.fieldname]?.df || m).filter((df) => !layout.includes(df.fieldtype) && !df.fieldtype.startsWith("Table") && !df.hidden && df.label && !empty(f.doc[df.fieldname]) && f.doc[df.fieldname] !== 0).map((df) => [__(df.label), String(f.doc[df.fieldname]).replace(/<[^>]*>/g, " ").replace(/\s+/g, " ").trim().slice(0, 600)]));
  return JSON.stringify({
    site: location.host, document_type: f.doctype, name: f.docname, is_new: !!f.is_new(), unsaved: !!f.is_dirty(),
    submitted: f.doc.docstatus, last_changed: f.doc.modified || null, changed_by: f.doc.modified_by || null, company: f.doc.company || null,
    missing_now: fields.filter((x) => x.required === "now" && x.value === null && !x.hidden).map((x) => x.label),
    fields, filled, tables, approval, buttons,
  });
})()
