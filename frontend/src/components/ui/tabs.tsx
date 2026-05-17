import React, { useState } from 'react';

export interface TabsProps {
  defaultValue?: string;
  value?: string;
  onValueChange?: (value: string) => void;
  children: React.ReactNode;
  className?: string;
}

export const Tabs: React.FC<TabsProps> = ({ 
  defaultValue, 
  value, 
  onValueChange, 
  children, 
  className = '' 
}) => {
  const [activeTab, setActiveTab] = useState(defaultValue || '');
  const currentValue = value !== undefined ? value : activeTab;

  const handleValueChange = (newValue: string) => {
    if (value === undefined) {
      setActiveTab(newValue);
    }
    onValueChange?.(newValue);
  };

  return (
    <div className={`w-full ${className}`}>
      {React.Children.map(children, child => 
        React.isValidElement(child) 
          ? React.cloneElement(child, { activeTab: currentValue, onTabChange: handleValueChange } as any)
          : child
      )}
    </div>
  );
};

export interface TabsListProps {
  children: React.ReactNode;
  className?: string;
  activeTab?: string;
  onTabChange?: (value: string) => void;
}

export const TabsList: React.FC<TabsListProps> = ({ 
  children, 
  className = '', 
  activeTab, 
  onTabChange 
}) => (
  <div className={`flex space-x-1 rounded-lg bg-gray-800 p-1 ${className}`}>
    {React.Children.map(children, child => 
      React.isValidElement(child) 
        ? React.cloneElement(child, { activeTab, onTabChange } as any)
        : child
    )}
  </div>
);

export interface TabsTriggerProps {
  value: string;
  children: React.ReactNode;
  className?: string;
  disabled?: boolean;
  activeTab?: string;
  onTabChange?: (value: string) => void;
}

export const TabsTrigger: React.FC<TabsTriggerProps> = ({ 
  value, 
  children, 
  className = '', 
  disabled = false,
  activeTab, 
  onTabChange 
}) => (
  <button
    className={`px-3 py-2 text-sm font-medium rounded-md transition-colors ${
      activeTab === value 
        ? 'bg-gray-700 text-white' 
        : 'text-gray-400 hover:text-white hover:bg-gray-700'
    } ${disabled ? 'opacity-50 cursor-not-allowed' : ''} ${className}`}
    onClick={() => !disabled && onTabChange?.(value)}
    disabled={disabled}
  >
    {children}
  </button>
);

export interface TabsContentProps {
  value: string;
  children: React.ReactNode;
  className?: string;
  activeTab?: string;
}

export const TabsContent: React.FC<TabsContentProps> = ({ 
  value, 
  children, 
  className = '', 
  activeTab 
}) => {
  if (activeTab !== value) return null;
  
  return (
    <div className={`mt-4 ${className}`}>
      {children}
    </div>
  );
};
