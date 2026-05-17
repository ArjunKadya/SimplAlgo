# Legacy Backup

This folder contains legacy files that were removed during the v3 API upgrade.

## Contents

### Backend Legacy Files
- `api_server.py` - Old API server implementation
- `legacy/` - Old API implementations including:
  - `main.py` - Legacy main application
  - `zerodha_client.py` - Old Zerodha client
  - `enhanced_routes.py` - Old v2 API routes
  - `zerodha_routes.py` - Old Zerodha routes

### Frontend Legacy Files
- `App_legacy.tsx` - Original App.tsx implementation
- `App_v3.tsx` - Intermediate v3 App.tsx
- `legacy/` - Legacy service implementations:
  - `enhancedApi.ts` - Old enhanced API service

## Migration Notes

The project was upgraded from mixed v2/legacy APIs to a clean v3 API architecture:

- **Old Structure**: Mixed `/api/`, `/api/v2/`, `/zerodha/` endpoints
- **New Structure**: Clean `/api/v3/` with consistent versioning aligned to Kite Connect v3

## Date
Migrated on: August 19, 2025

## Status
⚠️ These files are kept for reference only and should not be used in the active codebase.
