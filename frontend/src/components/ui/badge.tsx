import React from 'react';

export interface BadgeProps {
  variant?: 'default' | 'secondary' | 'destructive' | 'outline' | 'success' | 'warning';
  className?: string;
  children: React.ReactNode;
}

export const Badge: React.FC<BadgeProps> = ({ 
  variant = 'default', 
  className = '', 
  children 
}) => {
  const variantClasses = {
    default: 'bg-blue-600 text-blue-100',
    secondary: 'bg-gray-600 text-gray-100',
    destructive: 'bg-red-600 text-red-100',
    outline: 'border border-gray-600 text-gray-300 bg-transparent',
    success: 'bg-green-600 text-green-100',
    warning: 'bg-yellow-600 text-yellow-900'
  };

  return (
    <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${variantClasses[variant]} ${className}`}>
      {children}
    </span>
  );
};
