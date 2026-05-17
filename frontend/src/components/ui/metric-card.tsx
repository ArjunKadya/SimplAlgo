import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './index';
import { cn, formatCurrency, formatPercentage, getStatusColor } from '@/lib/utils';
import { TrendingUp, TrendingDown } from 'lucide-react';

interface MetricCardProps {
  title: string;
  value: string | number;
  change?: number;
  changeType?: 'currency' | 'percentage';
  format?: 'currency' | 'number' | 'percentage';
  icon?: React.ReactNode;
  className?: string;
  trend?: 'up' | 'down' | 'neutral';
  description?: string;
}

export const MetricCard: React.FC<MetricCardProps> = ({
  title,
  value,
  change,
  changeType = 'currency',
  format = 'currency',
  icon,
  className,
  trend,
  description
}) => {
  const formatValue = (val: string | number) => {
    if (typeof val === 'string') {
      return val;
    }
    switch (format) {
      case 'currency':
        return formatCurrency(val);
      case 'percentage':
        return formatPercentage(val);
      default:
        return val.toLocaleString('en-IN');
    }
  };

  const formatChange = (val: number) => {
    if (changeType === 'percentage') {
      return formatPercentage(val);
    }
    return formatCurrency(val);
  };

  const getTrendIcon = () => {
    if (trend === 'up' || (change !== undefined && change > 0)) {
      return <TrendingUp className="h-4 w-4 text-green-500" />;
    }
    if (trend === 'down' || (change !== undefined && change < 0)) {
      return <TrendingDown className="h-4 w-4 text-red-500" />;
    }
    return null;
  };

  return (
    <Card className={cn("transition-all duration-300 hover:shadow-lg", className)}>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium text-muted-foreground">
          {title}
        </CardTitle>
        {icon && <div className="h-4 w-4 text-muted-foreground">{icon}</div>}
      </CardHeader>
      <CardContent>
        <div className="flex items-center justify-between">
          <div className="text-2xl font-bold">
            {formatValue(value)}
          </div>
          <div className="flex items-center space-x-1">
            {getTrendIcon()}
          </div>
        </div>
        {change !== undefined && (
          <p className={cn(
            "text-xs mt-1",
            getStatusColor(change)
          )}>
            {change >= 0 ? '+' : ''}{formatChange(change)} from yesterday
          </p>
        )}
        {description && (
          <p className="text-xs text-muted-foreground mt-1">
            {description}
          </p>
        )}
      </CardContent>
    </Card>
  );
};
