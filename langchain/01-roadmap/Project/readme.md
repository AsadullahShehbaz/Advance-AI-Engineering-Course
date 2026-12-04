# Basic Lead Agent: TODO

## Phase 1: Foundation
- [ ] 1. Replace `UserContext` with `WorkspaceContext(workspace_id, sender_name, sender_email)`
- [ ] 2. Rewrite the dynamic prompt with outreach rules: short emails, no invented facts, opt-out line, stop on "no"
- [ ] 3. Create a `leads` table in Postgres (`id, name, email, company, source, status, last_contacted_at, follow_up_count, thread_id`)
- [ ] 4. Define lead statuses: `new → contacted → replied → bounced → unsubscribed`

## Phase 2: Knowledge and Leads
- [ ] 5. Index product page, pricing, case studies and FAQs into pgvector/Qdrant
- [ ] 6. Add the `search_company_info(query)` RAG tool
- [ ] 7. Add the `find_leads(industry, location)` tool (Apollo free tier, CSV import or Tavily search)
- [ ] 8. Add the `save_lead(...)` tool with duplicate checks

## Phase 3: Sending
- [ ] 9. Add the `send_email(lead_id, subject, body)` tool via Fastmail SMTP
- [ ] 10. Add safety checks inside the tool: block replied/bounced/unsubscribed leads, enforce a daily cap (20-30)
- [ ] 11. Add `HumanInTheLoopMiddleware` so you approve every email before it sends

## Phase 4: Replies and Follow-ups
- [ ] 12. Add the `check_replies()` tool (IMAP): match replies to leads, detect bounces, update statuses
- [ ] 13. Add a daily scheduler (APScheduler/cron): check replies, then draft follow-ups for leads with no reply after 3 days (max 2 follow-ups)

## Phase 5: Test and Ship
- [ ] 14. Test with your own 2-3 email addresses and edge cases (duplicate lead, "unsubscribe" reply, missing company info)
- [ ] 15. Wrap it in FastAPI: `/leads/import`, `/agent/run`, `/approvals`, `/replies/check`