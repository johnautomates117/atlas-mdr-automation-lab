# Privacy and Redaction

Cloud preview is designed to prove the workflow without sending sensitive data.

## Flow

1. A playbook reaches `ai.cloud_preview`.
2. The privacy router builds a cloud-preview payload.
3. The redactor replaces sensitive values with placeholders.
4. The tool returns `allowed_to_send=false`.
5. An audit event records the route as `CLOUD_PREVIEW`.

## Example

```json
{
  "hostname": "WIN-LAPTOP-22",
  "username": "alice",
  "file_path": "C:\\Users\\Public\\invoice_viewer.exe"
}
```

Becomes:

```json
{
  "hostname": "[HOSTNAME_1]",
  "username": "[USER_1]",
  "file_path": "[FILE_PATH_1]"
}
```

