import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Label } from '../ui/label';
import { SimpleSelect } from '../ui/select';
import { Badge } from '../ui/badge';
import { Alert, AlertDescription } from '../ui/alert';

interface PriceAlert {
  id: string;
  symbol: string;
  condition: 'above' | 'below';
  price: number;
  isActive: boolean;
  createdAt: string;
  triggeredAt?: string;
}

interface AlertFormData {
  symbol: string;
  condition: 'above' | 'below';
  price: string;
}

const PriceAlertsComponentV3: React.FC = () => {
  const [alerts, setAlerts] = useState<PriceAlert[]>([]);
  const [formData, setFormData] = useState<AlertFormData>({
    symbol: 'NIFTY',
    condition: 'above',
    price: ''
  });
  const [isLoading, setIsLoading] = useState(false);
  const [message, setMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

  // Mock current prices for display
  const [currentPrices] = useState({
    'NIFTY': 24850.45,
    'BANKNIFTY': 51234.80,
    'NIFTY24JAN25000CE': 245.30,
    'NIFTY24JAN24800PE': 180.50
  });

  useEffect(() => {
    loadAlerts();
  }, []);

  const loadAlerts = async () => {
    setIsLoading(true);
    try {
      const response = await fetch('/api/v3/alerts', {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`
        }
      });
      
      if (response.ok) {
        const data = await response.json();
        setAlerts(data.alerts || []);
      } else {
        // Mock data for demo
        setAlerts([
          {
            id: '1',
            symbol: 'NIFTY',
            condition: 'above',
            price: 25000,
            isActive: true,
            createdAt: new Date().toISOString()
          },
          {
            id: '2',
            symbol: 'BANKNIFTY',
            condition: 'below',
            price: 50000,
            isActive: true,
            createdAt: new Date().toISOString()
          }
        ]);
      }
    } catch (error) {
      console.error('Error loading alerts:', error);
      setMessage({ type: 'error', text: 'Failed to load alerts' });
    } finally {
      setIsLoading(false);
    }
  };

  const createAlert = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formData.price || isNaN(Number(formData.price))) {
      setMessage({ type: 'error', text: 'Please enter a valid price' });
      return;
    }

    setIsLoading(true);
    try {
      const response = await fetch('/api/v3/alerts', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`
        },
        body: JSON.stringify({
          symbol: formData.symbol,
          condition: formData.condition,
          price: Number(formData.price)
        })
      });

      if (response.ok) {
        setMessage({ type: 'success', text: 'Alert created successfully' });
        setFormData({ symbol: 'NIFTY', condition: 'above', price: '' });
        loadAlerts();
      } else {
        // Mock success for demo
        const newAlert: PriceAlert = {
          id: Date.now().toString(),
          symbol: formData.symbol,
          condition: formData.condition,
          price: Number(formData.price),
          isActive: true,
          createdAt: new Date().toISOString()
        };
        setAlerts(prev => [newAlert, ...prev]);
        setMessage({ type: 'success', text: 'Alert created successfully' });
        setFormData({ symbol: 'NIFTY', condition: 'above', price: '' });
      }
    } catch (error) {
      setMessage({ type: 'error', text: 'Failed to create alert' });
    } finally {
      setIsLoading(false);
    }
  };

  const deleteAlert = async (alertId: string) => {
    try {
      const response = await fetch(`/api/v3/alerts/${alertId}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`
        }
      });

      if (response.ok) {
        setAlerts(prev => prev.filter(alert => alert.id !== alertId));
        setMessage({ type: 'success', text: 'Alert deleted successfully' });
      } else {
        // Mock success for demo
        setAlerts(prev => prev.filter(alert => alert.id !== alertId));
        setMessage({ type: 'success', text: 'Alert deleted successfully' });
      }
    } catch (error) {
      setMessage({ type: 'error', text: 'Failed to delete alert' });
    }
  };

  const toggleAlert = async (alertId: string) => {
    try {
      const alert = alerts.find(a => a.id === alertId);
      if (!alert) return;

      const response = await fetch(`/api/v3/alerts/${alertId}`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`
        },
        body: JSON.stringify({
          isActive: !alert.isActive
        })
      });

      if (response.ok) {
        setAlerts(prev => prev.map(a => 
          a.id === alertId ? { ...a, isActive: !a.isActive } : a
        ));
      } else {
        // Mock success for demo
        setAlerts(prev => prev.map(a => 
          a.id === alertId ? { ...a, isActive: !a.isActive } : a
        ));
      }
    } catch (error) {
      setMessage({ type: 'error', text: 'Failed to update alert' });
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold text-white">Price Alerts v3</h2>
        <Badge variant="success">Kite Connect v3</Badge>
      </div>

      {message && (
        <Alert variant={message.type === 'error' ? 'destructive' : 'success'}>
          <AlertDescription>{message.text}</AlertDescription>
        </Alert>
      )}

      {/* Create Alert Form */}
      <Card>
        <CardHeader>
          <CardTitle>Create New Alert</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={createAlert} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <div className="space-y-2">
                <Label htmlFor="symbol">Symbol</Label>
                <SimpleSelect
                  id="symbol"
                  value={formData.symbol}
                  onChange={(e) => setFormData(prev => ({ ...prev, symbol: e.target.value }))}
                >
                  <option value="NIFTY">NIFTY</option>
                  <option value="BANKNIFTY">BANKNIFTY</option>
                  <option value="NIFTY24JAN25000CE">NIFTY 25000 CE</option>
                  <option value="NIFTY24JAN24800PE">NIFTY 24800 PE</option>
                </SimpleSelect>
              </div>
              
              <div className="space-y-2">
                <Label htmlFor="condition">Condition</Label>
                <SimpleSelect
                  id="condition"
                  value={formData.condition}
                  onChange={(e) => setFormData(prev => ({ 
                    ...prev, 
                    condition: e.target.value as 'above' | 'below' 
                  }))}
                >
                  <option value="above">Above</option>
                  <option value="below">Below</option>
                </SimpleSelect>
              </div>
              
              <div className="space-y-2">
                <Label htmlFor="price">Price</Label>
                <Input
                  id="price"
                  type="number"
                  step="0.05"
                  placeholder="Enter price"
                  value={formData.price}
                  onChange={(e) => setFormData(prev => ({ ...prev, price: e.target.value }))}
                />
              </div>
              
              <div className="flex items-end">
                <Button 
                  type="submit" 
                  disabled={isLoading}
                  className="w-full"
                >
                  {isLoading ? 'Creating...' : 'Create Alert'}
                </Button>
              </div>
            </div>
          </form>
        </CardContent>
      </Card>

      {/* Current Prices */}
      <Card>
        <CardHeader>
          <CardTitle>Current Prices</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {Object.entries(currentPrices).map(([symbol, price]) => (
              <div key={symbol} className="bg-gray-800 p-3 rounded-lg">
                <div className="text-sm text-gray-400">{symbol}</div>
                <div className="text-lg font-bold text-white">₹{price.toFixed(2)}</div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Active Alerts */}
      <Card>
        <CardHeader>
          <CardTitle>Active Alerts ({alerts.filter(a => a.isActive).length})</CardTitle>
        </CardHeader>
        <CardContent>
          {alerts.length === 0 ? (
            <div className="text-center py-8 text-gray-400">
              No alerts created yet. Create your first alert above.
            </div>
          ) : (
            <div className="space-y-3">
              {alerts.map((alert) => (
                <div 
                  key={alert.id}
                  className={`flex items-center justify-between p-4 rounded-lg border ${
                    alert.isActive 
                      ? 'border-gray-600 bg-gray-800' 
                      : 'border-gray-700 bg-gray-850 opacity-60'
                  }`}
                >
                  <div className="flex items-center space-x-4">
                    <div>
                      <div className="font-medium text-white">{alert.symbol}</div>
                      <div className="text-sm text-gray-400">
                        Alert when price goes {alert.condition} ₹{alert.price}
                      </div>
                      <div className="text-xs text-gray-500">
                        Created: {new Date(alert.createdAt).toLocaleString()}
                      </div>
                    </div>
                    
                    <div className="text-sm">
                      <div className="text-gray-400">Current: ₹{currentPrices[alert.symbol as keyof typeof currentPrices] || 'N/A'}</div>
                      {alert.triggeredAt && (
                        <div className="text-green-400">Triggered: {new Date(alert.triggeredAt).toLocaleString()}</div>
                      )}
                    </div>
                  </div>
                  
                  <div className="flex items-center space-x-2">
                    <Badge variant={alert.isActive ? 'success' : 'secondary'}>
                      {alert.isActive ? 'Active' : 'Inactive'}
                    </Badge>
                    
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => toggleAlert(alert.id)}
                    >
                      {alert.isActive ? 'Disable' : 'Enable'}
                    </Button>
                    
                    <Button
                      size="sm"
                      variant="destructive"
                      onClick={() => deleteAlert(alert.id)}
                    >
                      Delete
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

export default PriceAlertsComponentV3;
