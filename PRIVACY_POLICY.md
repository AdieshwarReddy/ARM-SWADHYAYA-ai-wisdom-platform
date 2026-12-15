# ADHI TATTVA — Privacy Policy & Data Handling Principles

**Effective Date:** 2026-12-15  
**Scope:** ADHI TATTVA (Phase 1 Local Prototype & Core Architecture)

## 1. Core Privacy Commitments

1. **No Mandatory Login or Signup:** Users can access all core scripture lookup, story retrieval, and reflective guidance features anonymously without creating an account.
2. **Temporary Session by Default:** By default, user problems and conversation history exist only in volatile session memory (`ephemeral` mode) and are cleared when the session ends or when the user clicks "Clear Session".
3. **Explicit Opt-In for Persistence:** Persistent local storage (SQLite) of saved verses, saved stories, or personal problem reflections is **disabled by default** and activated **only** when the user grants explicit consent.
4. **Data Isolation:** Each session is identified by a cryptographically random session UUID (`secrets.token_urlsafe`) and queries are strictly scoped to that `session_id`.
5. **Minimal Data Collection:** ADHI TATTVA does not collect names, phone numbers, email addresses, home addresses, or government identifiers.
6. **No Raw Personal Problems in Logs:** Application and diagnostic logs must never write raw user problem descriptions or personal reflections.
7. **No Unauthorized Training:** User conversations are never used for model training without separate, explicit opt-in consent.
8. **User Controls:** When persistent storage is consented to, users can export their session data as JSON and permanently delete all stored records at any time.
9. **Medical & Safety Boundaries:** ADHI TATTVA is an educational and reflective companion. It does not diagnose psychological or medical conditions, and does not build psychological profiles.

## 2. Uploaded Files (Future Multimodal Phases)

When image, document, or audio uploads are introduced in Phase 6, uploaded files will be treated as untrusted input, validated for size/type, processed in memory or isolated temporary storage, and deleted immediately after extraction unless the user explicitly chooses to save the extracted text locally.

