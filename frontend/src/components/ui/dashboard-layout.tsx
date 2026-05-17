import React from 'react';

export interface DashboardLayoutProps {
  children: React.ReactNode;
  className?: string;
}

export const DashboardLayout: React.FC<DashboardLayoutProps> = ({ 
  children, 
  className = '' 
}) => (
  <div className={`min-h-screen bg-gray-900 text-white ${className}`}>
    <div className="container mx-auto p-6">
      {children}
    </div>
  </div>
);
