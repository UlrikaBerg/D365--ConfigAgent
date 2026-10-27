# Document Management — CMP/UB01 to Standard-Temp/MTO1 comparison

**Compared:** 2026-10-27  
**Source:** CMP/UB01 (read-only)  
**Target:** Standard-Temp/MTO1  
**Scope:** Configuration comparison only. No documents, files, attachments, or connection configuration were copied.

## Azure DevOps deliverable update — 2026-10-27

In **Enterprise internal template**, set the MTO1 environment-complete flag to Yes and verified readback for Configuration items `7859` (Active document tables), `7860` (Document content types), `7862` (Document management parameters), and `7865` (Document types). These setup areas were compared and verified as matching between CMP/UB01 and MTO1. Environment-specific client-app registrations and SharePoint configuration remain unchecked and unchanged. No work-item states or other environment flags were altered.

## Summary

Document Management parameters, built-in document types, and file-extension definitions match on the queried fields. Neither company enables the Active document tables feature, and no active document table records exist. CMP/UB01 has two global document-routing client application entries; MTO1 has none. Those client-app registrations are environment-specific and were not copied.

| Setup area | CMP/UB01 | Standard-Temp/MTO1 | Result |
|---|---|---|---|
| Document parameters | Active tables No; 50 MB file-system limit; submit files to workflow Yes; default file/note/image/URL types blank | Same | Match |
| Built-in document types | File, Image, Note, URL with same groups, storage locations, and removal behavior | Same | Match |
| Supported file types | 30 records | 30 records; queried types and web-renderability flags match | Match for checked definitions |
| Active document tables | 0 | 0 | Match (empty) |
| Global document-routing client apps | 2 | 0 | Difference; registrations are environment-bound; not copied |

## Disposition

No target changes were made. Keep the environment-specific document-routing application registrations and connection settings separate. No document attachment data, external storage paths, or client credentials were transferred. No workflow or document processing tests were run.
