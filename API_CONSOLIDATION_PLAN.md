# 🔄 API Consolidation Plan

## **Current Problem**
- 6 different API files with overlapping functionality
- Duplicate type definitions and inconsistent error handling
- Mixed base URLs and approaches (RTK Query vs fetch)
- Future maintenance nightmare

## **Proposed Unified Architecture**

### **📁 New Structure**
```
src/services/
├── api/
│   ├── index.ts           # Main API client & base configuration
│   ├── types.ts           # All API types in one place
│   ├── auth.ts            # Authentication endpoints
│   ├── market.ts          # Market data endpoints  
│   ├── trading.ts         # Order management endpoints
│   ├── portfolio.ts       # Portfolio & positions
│   ├── quantitative.ts    # ML/AI analytics endpoints
│   └── realtime.ts        # WebSocket integration
├── hooks/
│   ├── useApi.ts          # Custom hook for API calls
│   ├── useMarketData.ts   # Real-time market data hook
│   └── useQuantData.ts    # Quantitative data hook
└── utils/
    ├── apiClient.ts       # Base HTTP client with interceptors
    └── websocket.ts       # WebSocket connection manager
```

### **🎯 Consolidation Benefits**
1. **Single Source of Truth** - All API logic in one place
2. **Consistent Error Handling** - Unified error responses
3. **Type Safety** - Shared types across all endpoints
4. **Better Testing** - Centralized mocking and testing
5. **Easier Maintenance** - One place to update API changes

## **Migration Strategy**

### **Phase 1: Create Unified API Client**
- Create `src/services/api/index.ts` with base configuration
- Consolidate all types into `src/services/api/types.ts`
- Create unified HTTP client with error handling

### **Phase 2: Migrate Endpoints**
- Migrate `kiteV3Api.ts` endpoints to new structure
- Merge `enhancedMarketApi.ts` features into `market.ts`
- Consolidate `quantApi.ts` into `quantitative.ts`

### **Phase 3: Update Components**
- Update all components to use unified API
- Remove old API files
- Update imports throughout codebase

### **Phase 4: RTK Query Integration**
- Add RTK Query hooks for real-time features
- Keep both fetch and RTK Query options
- Use RTK Query for caching and real-time data

## **Implementation Priority**
1. 🔴 **Critical**: Consolidate duplicate market data APIs
2. 🟡 **High**: Unify type definitions
3. 🟢 **Medium**: Migrate to hooks-based pattern
4. 🔵 **Low**: Optimize caching and performance
