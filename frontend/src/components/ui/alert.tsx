import React from 'react';

export interface AlertProps {
  variant?: 'default' | 'destructive' | 'warning' | 'success';
  className?: string;
  children: React.ReactNode;
}

export const Alert: React.FC<AlertProps> = ({ 
  variant = 'default', 
  className = '', 
  children 
}) => {
  const variantClasses = {
    default: 'border-gray-600 bg-gray-800 text-gray-100',
    destructive: 'border-red-600 bg-red-900/20 text-red-100',
    warning: 'border-yellow-600 bg-yellow-900/20 text-yellow-100',
    success: 'border-green-600 bg-green-900/20 text-green-100'
  };

  return (
    <div className={`rounded-lg border p-4 ${variantClasses[variant]} ${className}`}>
      {children}
    </div>
  );
};

export interface AlertDescriptionProps {
  className?: string;
  children: React.ReactNode;
}

export const AlertDescription: React.FC<AlertDescriptionProps> = ({ 
  className = '', 
  children 
}) => (
  <div className={`text-sm ${className}`}>
    {children}
  </div>
);
