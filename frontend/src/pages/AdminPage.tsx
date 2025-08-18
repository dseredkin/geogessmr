import React, { useState, useEffect } from 'react';
import { Shield, Users, DollarSign, Plus, RefreshCw, Settings } from 'lucide-react';
import { adminAPI, balanceAPI } from '../utils/api';
import { TransactionHistory } from '../types';
import { useAuth } from '../hooks/useAuth';
import { Navigate } from 'react-router-dom';
import { STRINGS, ROUTES } from '../constants';

const AdminPage: React.FC = () => {
  const { user } = useAuth();
  const [allTransactions, setAllTransactions] = useState<TransactionHistory[]>([]);
  const [loading, setLoading] = useState(false);
  const [topUpUserId, setTopUpUserId] = useState('');
  const [topUpAmount, setTopUpAmount] = useState('');
  const [message, setMessage] = useState('');
  const [messageType, setMessageType] = useState<'success' | 'error'>('success');

  if (user?.role !== 'ADMIN') {
    return <Navigate to={ROUTES.HOME} replace />;
  }

  const showMessage = (text: string, type: 'success' | 'error') => {
    setMessage(text);
    setMessageType(type);
    setTimeout(() => setMessage(''), 5000);
  };

  const fetchAllTransactions = async () => {
    try {
      setLoading(true);
      const response = await balanceAPI.getHistory();
      setAllTransactions([response.data]);
    } catch (error: any) {
      showMessage(error.response?.data?.detail || STRINGS.MSG_DATA_LOAD_ERROR, 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAllTransactions();
  }, []);

  const handleTopUpUser = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!topUpUserId || !topUpAmount || parseFloat(topUpAmount) <= 0) {
      showMessage(STRINGS.MSG_ENTER_CORRECT_DATA, 'error');
      return;
    }

    try {
      await balanceAPI.topUp({ amount: topUpAmount });
      setTopUpUserId('');
      setTopUpAmount('');
      showMessage(`${STRINGS.ADMIN_USER_TOPPED_UP} ${topUpUserId} ${topUpAmount} ${STRINGS.ADMIN_CREDITS}`, 'success');
      fetchAllTransactions();
    } catch (error: any) {
      showMessage(error.response?.data?.detail || STRINGS.MSG_TOP_UP_ERROR, 'error');
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString('en-US');
  };

  const formatAmount = (amount: string) => {
    const num = parseFloat(amount);
    return num > 0 ? `+${amount}` : amount;
  };

  const getTotalTransactions = () => {
    return allTransactions.reduce((total, user) => total + user.transactions.length, 0);
  };

  const getTotalUsers = () => {
    return allTransactions.length;
  };

  const getAllTransactions = () => {
    return allTransactions.flatMap(user => 
      user.transactions.map(transaction => ({
        ...transaction,
        userId: user.balance.owner_id,
        currentBalance: user.balance.amount
      }))
    ).sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime());
  };

  return (
    <div className="container">
      <h1 style={{ marginBottom: '32px', display: 'flex', alignItems: 'center', gap: '12px' }}>
        <Shield size={32} />
        {STRINGS.ADMIN_TITLE}
      </h1>

      {message && (
        <div className={`alert alert-${messageType === 'success' ? 'success' : 'error'}`}>
          {message}
        </div>
      )}

      <div className="grid grid-2">
        <div className="card">
          <h3 style={{ marginBottom: '20px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Settings size={24} />
            {STRINGS.ADMIN_USER_MANAGEMENT}
          </h3>
          
          <form onSubmit={handleTopUpUser}>
            <div className="form-group">
              <label className="form-label">{STRINGS.ADMIN_USER_ID}</label>
              <input
                type="number"
                value={topUpUserId}
                onChange={(e) => setTopUpUserId(e.target.value)}
                className="form-control"
                placeholder={STRINGS.ADMIN_USER_ID}
                min="1"
              />
            </div>
            
            <div className="form-group">
              <label className="form-label">{STRINGS.ADMIN_TOP_UP_AMOUNT}</label>
              <div style={{ display: 'flex', gap: '8px' }}>
                <input
                  type="number"
                  value={topUpAmount}
                  onChange={(e) => setTopUpAmount(e.target.value)}
                  className="form-control"
                  placeholder={STRINGS.BALANCE_AMOUNT}
                  min="0.01"
                  step="0.01"
                />
                <button type="submit" className="btn btn-primary">
                  <Plus size={16} />
                  {STRINGS.ADMIN_TOP_UP_BUTTON}
                </button>
              </div>
            </div>
          </form>
        </div>

        <div className="card">
          <h3 style={{ marginBottom: '20px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Users size={24} />
            {STRINGS.ADMIN_SYSTEM_STATS}
          </h3>
          
          <div style={{ display: 'grid', gap: '16px' }}>
            <div style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              padding: '12px',
              background: '#f8f9fa',
              borderRadius: '8px'
            }}>
              <span>{STRINGS.ADMIN_TOTAL_USERS}:</span>
              <strong style={{ color: '#007bff' }}>{getTotalUsers()}</strong>
            </div>
            
            <div style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              padding: '12px',
              background: '#f8f9fa',
              borderRadius: '8px'
            }}>
              <span>{STRINGS.ADMIN_TOTAL_TRANSACTIONS}:</span>
              <strong style={{ color: '#28a745' }}>{getTotalTransactions()}</strong>
            </div>
          </div>

          <button
            onClick={fetchAllTransactions}
            disabled={loading}
            className="btn btn-secondary"
            style={{ width: '100%', marginTop: '16px' }}
          >
            <RefreshCw size={16} className={loading ? 'spin' : ''} />
            {STRINGS.ADMIN_REFRESH_DATA}
          </button>
        </div>
      </div>

      <div className="card">
        <div style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: '20px'
        }}>
          <h3 style={{ margin: 0, display: 'flex', alignItems: 'center', gap: '8px' }}>
            <DollarSign size={24} />
            {STRINGS.ADMIN_ALL_TRANSACTIONS}
          </h3>
        </div>

        {loading ? (
          <div className="loading">
            <div className="spinner"></div>
          </div>
        ) : getAllTransactions().length === 0 ? (
          <p style={{ textAlign: 'center', color: '#666', padding: '40px' }}>
            {STRINGS.ADMIN_NO_TRANSACTIONS}
          </p>
        ) : (
          <div style={{ overflowX: 'auto' }}>
            <table className="table">
              <thead>
                <tr>
                  <th>{STRINGS.TABLE_TRANSACTION_ID}</th>
                  <th>{STRINGS.TABLE_USER_ID}</th>
                  <th>{STRINGS.TABLE_DATE}</th>
                  <th>{STRINGS.TABLE_AMOUNT}</th>
                  <th>{STRINGS.TABLE_TYPE}</th>
                  <th>{STRINGS.TABLE_USER_BALANCE}</th>
                  <th>{STRINGS.TABLE_TASK_ID}</th>
                </tr>
              </thead>
              <tbody>
                {getAllTransactions().map((transaction) => (
                  <tr key={`${transaction.userId}-${transaction.id}`}>
                    <td>#{transaction.id}</td>
                    <td>
                      <span style={{
                        padding: '4px 8px',
                        background: '#e3f2fd',
                        borderRadius: '4px',
                        fontWeight: '500'
                      }}>
                        #{transaction.userId}
                      </span>
                    </td>
                    <td>{formatDate(transaction.timestamp)}</td>
                    <td style={{ 
                      color: parseFloat(transaction.amount) > 0 ? '#28a745' : '#dc3545',
                      fontWeight: 'bold'
                    }}>
                      {formatAmount(transaction.amount)} {STRINGS.BALANCE_CREDITS}
                    </td>
                    <td>
                      <span style={{
                        padding: '4px 8px',
                        borderRadius: '4px',
                        fontSize: '12px',
                        fontWeight: '500',
                        background: parseFloat(transaction.amount) > 0 ? '#d4edda' : '#f8d7da',
                        color: parseFloat(transaction.amount) > 0 ? '#155724' : '#721c24'
                      }}>
                        {parseFloat(transaction.amount) > 0 ? STRINGS.TRANSACTION_TOP_UP : STRINGS.TRANSACTION_WITHDRAWAL}
                      </span>
                    </td>
                    <td style={{ color: '#28a745', fontWeight: '500' }}>
                      {transaction.currentBalance} {STRINGS.BALANCE_CREDITS}
                    </td>
                    <td>
                      {transaction.task_id ? (
                        <span style={{ color: '#007bff' }}>
                          #{transaction.task_id}
                        </span>
                      ) : (
                        '—'
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <div className="card" style={{ marginTop: '20px' }}>
        <h3 style={{ marginBottom: '16px' }}>{STRINGS.ADMIN_CAPABILITIES_TITLE}</h3>
        <div style={{ display: 'grid', gap: '8px', fontSize: '14px', color: '#666' }}>
          <div>• {STRINGS.ADMIN_CAP_TOPUP_ANY_USER}</div>
          <div>• {STRINGS.ADMIN_CAP_VIEW_ALL_TRANSACTIONS}</div>
          <div>• {STRINGS.ADMIN_CAP_MONITOR_ACTIVITY}</div>
          <div>• {STRINGS.ADMIN_CAP_USAGE_STATISTICS}</div>
        </div>
      </div>
    </div>
  );
};

export default AdminPage;
