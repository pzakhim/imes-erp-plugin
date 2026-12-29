# Danh Mục 17 Công Cụ `imes-knowledge` MCP

Địa chỉ chung `https://<tên miền>/mcp` (Streamable HTTP). Công ty được xác định từ khóa kết nối, không cần chỉ định khi gọi công cụ. `*` = bắt buộc. Các công cụ trả danh sách đều nhận `page`, `limit`, và trả `total` cùng `nextPage` khi còn trang.

| Công cụ | Tham số | Trả về |
|---|---|---|
| `search_doctypes` | `keywords*` (1–8 tên) | `matches[]` (`name`, `match`, `vi`, `module`, `childTable`), `noMatch[]`, `note` |
| `search_reports` | `keywords`, `doctype` (cần ít nhất một) | `matches[]` (`name`, `match`, `vi`, `module`, `doctype`), `noMatch[]`, `note` |
| `find_fields` | `query`, `doctype` (cần ít nhất một) | `fields[]` (`doctype` nếu ở bảng con, `fieldname`, `label`, `vi`, `fieldtype`, `options`) |
| `find_error_source` | `message*`, `doctype` | `rules[]` (`doctype`, `message`, `condition`, `events`, `symbol`) |
| `get_doctype_context` | `doctype*` | `module`, `isSubmittable`, `childTables`, `counts`, `parents`, `classOverrides` |
| `get_relations` | `doctype*`, `direction` (`out`/`in`) | `out`: `childTables`, `links`; `in`: `embeddedIn`, `linkedFrom[]` |
| `find_join_path` | `from_doctype*`, `to_doctype*` | `paths[]`, mỗi bước có `to` và `on` (điều kiện nối) |
| `plan_list_query` | `doctype*`, `conditions[]` (`field*`, `operator`, `value*`) | `complete`, `filters`, `listUrl`, `choose`, `unresolved`, `fields`, `distinct`; không có điều kiện: `availableFilters` |
| `get_form_contract` | `doctype*`, `include_child_tables`, `only_mandatory`, `fieldname` | `fields[]`, `setBySystem[]`, `conditionalMandatory`, `hiddenMandatoryConflicts`, `childTables[]` |
| `get_validation_rules` | `doctype*`, `event` | `rules[]` (`message`, `vi`, `condition`, `events`, `kind`), `availableEvents`, `withoutEvent` |
| `get_doc_interactions` | `doctype*`, `event` | `interactions[]` (`doctype`, `operation`, `events`) |
| `get_client_rules` | `doctype*` | `fieldRules[]`, `buttons[]`, `scripts[]` |
| `get_doctype_apis` | `doctype*` | `apis[]` (`symbol`, `signature`) |
| `get_code_snippet` | `doctype` hoặc `report`, `symbol`, `path`, `max_chars` | không có `symbol`/`path`: mục lục; có: đoạn mã |
| `get_hook_chain` | `doctype`, `event`, `method` | `docEvents[]`, `classOverrides[]`, `methodOverrides[]`, `listJs[]` |
| `get_workflow_packet` | `doctype` hoặc `workflow` | `workflowStateField`, `states[]`, `transitions[]` |
| `wiki_feedback` | `target_ref*`, `message*`, `category`, `priority` | Xác nhận đã ghi nhận |
