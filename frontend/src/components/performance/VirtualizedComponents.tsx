import React, { useMemo, useCallback, memo } from 'react';
import { FixedSizeList as List } from 'react-window';

interface VirtualizedTableProps {
  data: any[];
  columns: {
    key: string;
    label: string;
    width: number;
    render?: (value: any, row: any) => React.ReactNode;
  }[];
  height: number;
  rowHeight: number;
  className?: string;
}

// Memoized row component for optimal performance
const VirtualizedRow = memo(({ index, style, data }: any) => {
  const { items, columns, onRowClick } = data;
  const row = items[index];

  return (
    <div
      style={style}
      className={`flex border-b border-gray-700 hover:bg-gray-800 transition-colors cursor-pointer ${
        index % 2 === 0 ? 'bg-gray-900' : 'bg-gray-850'
      }`}
      onClick={() => onRowClick?.(row, index)}
    >
      {columns.map((column: any) => (
        <div
          key={column.key}
          className="px-4 py-2 flex items-center"
          style={{ width: column.width, minWidth: column.width }}
        >
          {column.render ? column.render(row[column.key], row) : row[column.key]}
        </div>
      ))}
    </div>
  );
});

VirtualizedRow.displayName = 'VirtualizedRow';

// Performance-optimized virtualized table component
export const VirtualizedTable: React.FC<VirtualizedTableProps> = memo(({
  data,
  columns,
  height,
  rowHeight,
  className = '',
  ...props
}) => {
  const onRowClick = useCallback((row: any, index: number) => {
    console.log('Row clicked:', row, index);
  }, []);

  const itemData = useMemo(() => ({
    items: data,
    columns,
    onRowClick
  }), [data, columns, onRowClick]);

  const totalWidth = useMemo(() => 
    columns.reduce((sum, col) => sum + col.width, 0), 
    [columns]
  );

  return (
    <div className={`bg-gray-900 rounded-lg border border-gray-700 overflow-hidden ${className}`}>
      {/* Header */}
      <div 
        className="flex bg-gray-800 border-b border-gray-700"
        style={{ width: totalWidth }}
      >
        {columns.map((column) => (
          <div
            key={column.key}
            className="px-4 py-3 font-semibold text-gray-300 text-sm uppercase tracking-wide"
            style={{ width: column.width, minWidth: column.width }}
          >
            {column.label}
          </div>
        ))}
      </div>

      {/* Virtualized Rows */}
      <List
        height={height}
        itemCount={data.length}
        itemSize={rowHeight}
        itemData={itemData}
        width={totalWidth}
        {...props}
      >
        {VirtualizedRow}
      </List>
    </div>
  );
});

VirtualizedTable.displayName = 'VirtualizedTable';

// Performance-optimized market data component
interface OptimizedMarketDataProps {
  data: any[];
  maxItems?: number;
}

export const OptimizedMarketData: React.FC<OptimizedMarketDataProps> = memo(({ 
  data, 
  maxItems = 1000 
}) => {
  // Memoized data processing
  const processedData = useMemo(() => {
    return data.slice(0, maxItems).map((item, index) => ({
      ...item,
      id: item.id || index,
      changeColor: item.change >= 0 ? 'text-green-400' : 'text-red-400',
      changeIcon: item.change >= 0 ? '↑' : '↓'
    }));
  }, [data, maxItems]);

  const columns = useMemo(() => [
    {
      key: 'symbol',
      label: 'Symbol',
      width: 120,
      render: (value: string) => (
        <span className="font-semibold text-blue-400">{value}</span>
      )
    },
    {
      key: 'ltp',
      label: 'LTP',
      width: 100,
      render: (value: number) => (
        <span className="font-mono">₹{value.toFixed(2)}</span>
      )
    },
    {
      key: 'change',
      label: 'Change',
      width: 100,
      render: (value: number, row: any) => (
        <span className={`font-mono ${row.changeColor}`}>
          {row.changeIcon} {Math.abs(value).toFixed(2)}
        </span>
      )
    },
    {
      key: 'volume',
      label: 'Volume',
      width: 120,
      render: (value: number) => (
        <span className="font-mono text-gray-300">
          {(value / 1000).toFixed(0)}K
        </span>
      )
    },
    {
      key: 'high',
      label: 'High',
      width: 100,
      render: (value: number) => (
        <span className="font-mono text-green-400">₹{value.toFixed(2)}</span>
      )
    },
    {
      key: 'low',
      label: 'Low',
      width: 100,
      render: (value: number) => (
        <span className="font-mono text-red-400">₹{value.toFixed(2)}</span>
      )
    }
  ], []);

  return (
    <VirtualizedTable
      data={processedData}
      columns={columns}
      height={400}
      rowHeight={48}
      className="w-full"
    />
  );
});

OptimizedMarketData.displayName = 'OptimizedMarketData';

// Memoized option chain row for better performance
export const MemoizedOptionRow = memo(({ 
  option, 
  maxPain, 
  onStrikeClick 
}: { 
  option: any; 
  maxPain: number; 
  onStrikeClick: (strike: number) => void; 
}) => {
  const handleStrikeClick = useCallback(() => {
    onStrikeClick(option.strike);
  }, [option.strike, onStrikeClick]);

  const getOIColor = useCallback((oi: number) => {
    if (oi > 40000) return 'bg-red-50 text-red-900 border border-red-200';
    if (oi > 25000) return 'bg-amber-50 text-amber-900 border border-amber-200';
    return 'bg-emerald-50 text-emerald-900 border border-emerald-200';
  }, []);

  const getChangeColor = useCallback((change: number) => {
    return change >= 0 ? 'text-green-700 font-semibold' : 'text-red-700 font-semibold';
  }, []);

  return (
    <tr className="hover:bg-blue-50 transition-colors duration-150">
      {/* CALLS */}
      <td className={`px-3 py-3 text-sm font-medium ${getOIColor(option.call_oi)}`}>
        {option.call_oi.toLocaleString()}
      </td>
      <td className="px-3 py-3 text-sm text-gray-800 font-medium">
        {option.call_volume.toLocaleString()}
      </td>
      <td className="px-3 py-3 text-sm font-bold">
        ₹{option.call_ltp.toFixed(2)}
      </td>
      <td className={`px-3 py-3 text-sm font-bold border-r-2 border-gray-300 ${getChangeColor(option.call_change)}`}>
        {option.call_change >= 0 ? '+' : ''}{option.call_change.toFixed(2)}
      </td>
      
      {/* STRIKE */}
      <td 
        className={`px-4 py-3 text-sm font-black text-center border-x-2 border-yellow-400 cursor-pointer ${
          option.strike === maxPain 
            ? 'bg-gradient-to-r from-purple-300 to-purple-400 text-purple-900' 
            : 'bg-gradient-to-r from-yellow-200 to-yellow-300 text-yellow-900'
        }`}
        onClick={handleStrikeClick}
      >
        {option.strike}
        {option.strike === maxPain && <div className="text-xs font-bold">MAX PAIN</div>}
      </td>
      
      {/* PUTS */}
      <td className={`px-3 py-3 text-sm font-bold border-l-2 border-gray-300 ${getChangeColor(option.put_change)}`}>
        {option.put_change >= 0 ? '+' : ''}{option.put_change.toFixed(2)}
      </td>
      <td className="px-3 py-3 text-sm font-bold">
        ₹{option.put_ltp.toFixed(2)}
      </td>
      <td className="px-3 py-3 text-sm text-gray-800 font-medium">
        {option.put_volume.toLocaleString()}
      </td>
      <td className={`px-3 py-3 text-sm font-medium ${getOIColor(option.put_oi)}`}>
        {option.put_oi.toLocaleString()}
      </td>
    </tr>
  );
});

MemoizedOptionRow.displayName = 'MemoizedOptionRow';

export default VirtualizedTable;
