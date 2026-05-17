import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import AuthCallback from './components/auth/AuthCallback';
import MainApp from './components/layout/MainApp';
import './App.css';

function App() {
  return (
    <Router>
      <Routes>
        {/* Auth Callback Route (standalone) */}
        <Route path="/auth/callback" element={<AuthCallback />} />
        
        {/* Main Dashboard Routes with Layout */}
        <Route path="/dashboard/*" element={<MainApp />} />
        
        {/* Token Management with Layout */}
        <Route path="/token-management" element={
          <MainApp defaultSection="token-management" />
        } />
        
        {/* Other pages with Layout */}
        <Route path="/quant" element={
          <MainApp defaultSection="quant-analytics" />
        } />
        <Route path="/ai-strategy" element={
          <MainApp defaultSection="ai-strategies" />
        } />
        <Route path="/master-signals" element={
          <MainApp defaultSection="master-signals" />
        } />
        <Route path="/price-alerts" element={
          <MainApp defaultSection="price-alerts" />
        } />
        <Route path="/option-chain" element={
          <MainApp defaultSection="option-chain" />
        } />
        <Route path="/market-depth" element={
          <MainApp defaultSection="market-depth" />
        } />
        <Route path="/technical" element={
          <MainApp defaultSection="technical" />
        } />
        <Route path="/strategy-builder" element={
          <MainApp defaultSection="strategy-builder" />
        } />
        
        {/* Default Route */}
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </Router>
  );
}

export default App;
