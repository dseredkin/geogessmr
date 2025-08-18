import React, { useState, useEffect } from 'react';
import { History, Camera, DollarSign, CheckCircle, XCircle, Clock, RefreshCw, Search, X } from 'lucide-react';
import { predictionAPI, balanceAPI } from '../utils/api';
import { MLTaskHistory, TransactionHistory, MLTask } from '../types';
import { STRINGS, COLORS } from '../constants';
import TaskDetailsModal from '../components/TaskDetailsModal';

const HistoryPage: React.FC = () => {
  const [mlHistory, setMlHistory] = useState<MLTaskHistory | null>(null);
  const [transactionHistory, setTransactionHistory] = useState<TransactionHistory | null>(null);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState<'predictions' | 'transactions'>('predictions');
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedTask, setSelectedTask] = useState<MLTask | null>(null);
  const [isModalOpen, setIsModalOpen] = useState(false);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [mlResponse, transactionResponse] = await Promise.all([
        predictionAPI.getHistory(),
        balanceAPI.getHistory()
      ]);
      setMlHistory(mlResponse.data);
      setTransactionHistory(transactionResponse.data);
    } catch (error: any) {
      console.error('Failed to fetch history:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleTaskClick = (task: MLTask) => {
    setSelectedTask(task);
    setIsModalOpen(true);
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString('en-US');
  };

  const formatAmount = (amount: string) => {
    const num = parseFloat(amount);
    return num > 0 ? `+${amount}` : amount;
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'SUCCEEDED':
        return <CheckCircle size={16} style={{ color: COLORS.SUCCESS }} />;
      case 'FAILED':
        return <XCircle size={16} style={{ color: COLORS.ERROR }} />;
      case 'RUNNING':
      case 'PENDING':
        return <Clock size={16} style={{ color: COLORS.WARNING }} />;
      default:
        return null;
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case 'SUCCEEDED':
        return STRINGS.STATUS_SUCCEEDED;
      case 'FAILED':
        return STRINGS.STATUS_FAILED;
      case 'RUNNING':
        return STRINGS.STATUS_RUNNING;
      case 'PENDING':
        return STRINGS.STATUS_PENDING;
      default:
        return status;
    }
  };

  // Filter functions
  const filteredPredictions = mlHistory?.tasks.filter(task => {
    if (!searchQuery) return true;
    const query = searchQuery.toLowerCase();
    return (
      task.id.toString().includes(query) ||
      task.model_name.toLowerCase().includes(query) ||
      task.status.toLowerCase().includes(query) ||
                                    (task.result?.location_name?.toLowerCase().includes(query)) ||
      formatDate(task.created_at).toLowerCase().includes(query)
    );
  }) || [];

  const filteredTransactions = transactionHistory?.transactions.filter(transaction => {
    if (!searchQuery) return true;
    const query = searchQuery.toLowerCase();
    const transactionType = parseFloat(transaction.amount) > 0 ? STRINGS.TRANSACTION_TOP_UP : STRINGS.TRANSACTION_WITHDRAWAL;
    return (
      transaction.id.toString().includes(query) ||
      transaction.amount.includes(query) ||
      transactionType.toLowerCase().includes(query) ||
      (transaction.task_id?.toString().includes(query)) ||
      formatDate(transaction.timestamp).toLowerCase().includes(query)
    );
  }) || [];

  const clearSearch = () => {
    setSearchQuery('');
  };

  return (
    <div className="container">
      <div style={{ 
        display: 'flex', 
        justifyContent: 'space-between', 
        alignItems: 'center', 
        marginBottom: '32px' 
      }}>
        <h1 style={{ display: 'flex', alignItems: 'center', gap: '12px', margin: 0 }}>
          <History size={32} />
          {STRINGS.HISTORY_TITLE}
        </h1>
        
        <button
          onClick={fetchData}
          disabled={loading}
          className="btn btn-secondary"
        >
          <RefreshCw size={16} className={loading ? 'spin' : ''} />
          {STRINGS.COMMON_REFRESH}
        </button>
      </div>

      {/* Search Bar */}
      <div className="card" style={{ marginBottom: '20px' }}>
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '12px',
          padding: '16px',
          borderRadius: '8px',
          background: COLORS.GRAY_50
        }}>
          <Search size={20} style={{ color: COLORS.TEXT_SECONDARY }} />
          <input
            type="text"
            placeholder={activeTab === 'predictions' ? STRINGS.SEARCH_PREDICTIONS : STRINGS.SEARCH_TRANSACTIONS}
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            style={{
              flex: 1,
              border: 'none',
              background: 'transparent',
              outline: 'none',
              fontSize: '16px',
              color: COLORS.TEXT_PRIMARY
            }}
          />
          {searchQuery && (
            <button
              onClick={clearSearch}
              style={{
                background: 'none',
                border: 'none',
                cursor: 'pointer',
                color: COLORS.TEXT_SECONDARY,
                padding: '4px'
              }}
            >
              <X size={16} />
            </button>
          )}
        </div>
        {searchQuery && (
          <div style={{ 
            padding: '8px 16px', 
            fontSize: '14px', 
            color: COLORS.TEXT_SECONDARY,
            borderTop: `1px solid ${COLORS.BORDER}`
          }}>
            {activeTab === 'predictions' ? 
              `${filteredPredictions.length} prediction(s) found` : 
              `${filteredTransactions.length} transaction(s) found`
            }
          </div>
        )}
      </div>

      <div className="card">
        <div style={{ 
          display: 'flex', 
          borderBottom: '1px solid #ddd',
          marginBottom: '24px'
        }}>
          <button
            onClick={() => setActiveTab('predictions')}
            style={{
              padding: '12px 24px',
              border: 'none',
              background: activeTab === 'predictions' ? COLORS.PRIMARY : 'transparent',
              color: activeTab === 'predictions' ? 'white' : COLORS.TEXT_SECONDARY,
              borderRadius: '8px 8px 0 0',
              cursor: 'pointer',
              fontWeight: '500',
              display: 'flex',
              alignItems: 'center',
              gap: '8px'
            }}
          >
            <Camera size={16} />
            {STRINGS.HISTORY_PREDICTIONS} ({filteredPredictions.length})
          </button>
          
          <button
            onClick={() => setActiveTab('transactions')}
            style={{
              padding: '12px 24px',
              border: 'none',
              background: activeTab === 'transactions' ? COLORS.PRIMARY : 'transparent',
              color: activeTab === 'transactions' ? 'white' : COLORS.TEXT_SECONDARY,
              borderRadius: '8px 8px 0 0',
              cursor: 'pointer',
              fontWeight: '500',
              display: 'flex',
              alignItems: 'center',
              gap: '8px'
            }}
          >
            <DollarSign size={16} />
            {STRINGS.HISTORY_TRANSACTIONS} ({filteredTransactions.length})
          </button>
        </div>

        {loading && (
          <div className="loading">
            <div className="spinner"></div>
          </div>
        )}

        {!loading && activeTab === 'predictions' && (
          <div>
            <h3 style={{ marginBottom: '20px' }}>{STRINGS.HISTORY_PREDICTIONS_TITLE}</h3>
            
            {filteredPredictions.length === 0 ? (
              <p style={{ textAlign: 'center', color: COLORS.TEXT_SECONDARY, padding: '40px' }}>
                {searchQuery ? STRINGS.SEARCH_NO_RESULTS : STRINGS.HISTORY_NO_PREDICTIONS}
              </p>
            ) : (
              <div style={{ overflowX: 'auto' }}>
                <table className="table">
                  <thead>
                    <tr>
                      <th>{STRINGS.PREDICT_TASK_ID}</th>
                      <th>{STRINGS.TABLE_DATE}</th>
                      <th>{STRINGS.TABLE_MODEL}</th>
                      <th>{STRINGS.TABLE_STATUS}</th>
                      <th>{STRINGS.TABLE_RESULT}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredPredictions.map((task) => (
                      <tr key={task.id}>
                        <td>
                          <button
                            onClick={() => handleTaskClick(task)}
                            style={{
                              background: 'none',
                              border: 'none',
                              color: COLORS.PRIMARY,
                              cursor: 'pointer',
                              textDecoration: 'underline',
                              fontWeight: '500'
                            }}
                          >
                            #{task.id}
                          </button>
                        </td>
                        <td>{formatDate(task.created_at)}</td>
                        <td>{task.model_name}</td>
                        <td>
                          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                            {getStatusIcon(task.status)}
                            {getStatusText(task.status)}
                          </div>
                        </td>
                        <td>
                          {task.result ? (
                            <span style={{ 
                              padding: '4px 8px',
                              background: '#e3f2fd',
                              borderRadius: '4px',
                              fontWeight: '500'
                            }}>
                              🌍 {task.result.location_name}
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
        )}

        {!loading && activeTab === 'transactions' && (
          <div>
            <h3 style={{ marginBottom: '20px' }}>{STRINGS.HISTORY_TRANSACTIONS_TITLE}</h3>
            
            {filteredTransactions.length === 0 ? (
              <p style={{ textAlign: 'center', color: COLORS.TEXT_SECONDARY, padding: '40px' }}>
                {searchQuery ? STRINGS.SEARCH_NO_RESULTS : STRINGS.HISTORY_NO_TRANSACTIONS}
              </p>
            ) : (
              <div>
                {transactionHistory && (
                  <div style={{ 
                    background: COLORS.GRAY_50, 
                    padding: '16px', 
                    borderRadius: '8px', 
                    marginBottom: '20px',
                    textAlign: 'center'
                  }}>
                    <div style={{ fontSize: '24px', fontWeight: 'bold', color: COLORS.SUCCESS }}>
                      {transactionHistory.balance.amount} {STRINGS.BALANCE_CREDITS}
                    </div>
                    <div style={{ color: COLORS.TEXT_SECONDARY }}>{STRINGS.BALANCE_CURRENT}</div>
                  </div>
                )}

                <div style={{ overflowX: 'auto' }}>
                  <table className="table">
                    <thead>
                      <tr>
                        <th>{STRINGS.PREDICT_TASK_ID}</th>
                        <th>{STRINGS.TABLE_DATE}</th>
                        <th>{STRINGS.TABLE_AMOUNT}</th>
                        <th>{STRINGS.TABLE_TYPE}</th>
                        <th>{STRINGS.TABLE_TASK_ID}</th>
                      </tr>
                    </thead>
                    <tbody>
                      {filteredTransactions.map((transaction) => (
                        <tr key={transaction.id}>
                          <td>#{transaction.id}</td>
                          <td>{formatDate(transaction.timestamp)}</td>
                          <td style={{ 
                            color: parseFloat(transaction.amount) > 0 ? COLORS.SUCCESS : COLORS.ERROR,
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
                              background: parseFloat(transaction.amount) > 0 ? COLORS.SUCCESS_LIGHT : COLORS.ERROR_LIGHT,
                              color: parseFloat(transaction.amount) > 0 ? COLORS.SUCCESS_TEXT : COLORS.ERROR_TEXT
                            }}>
                              {parseFloat(transaction.amount) > 0 ? STRINGS.TRANSACTION_TOP_UP : STRINGS.TRANSACTION_WITHDRAWAL}
                            </span>
                          </td>
                          <td>
                            {transaction.task_id ? (
                              <button
                                onClick={() => {
                                  const task = mlHistory?.tasks.find(t => t.id === transaction.task_id);
                                  if (task) {
                                    handleTaskClick(task);
                                  }
                                }}
                                style={{
                                  background: 'none',
                                  border: 'none',
                                  color: COLORS.PRIMARY,
                                  cursor: 'pointer',
                                  textDecoration: 'underline',
                                  fontWeight: '500'
                                }}
                              >
                                #{transaction.task_id}
                              </button>
                            ) : (
                              '—'
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      <div className="card" style={{ marginTop: '20px' }}>
        <h3 style={{ marginBottom: '16px' }}>{STRINGS.HISTORY_INFO_TITLE}</h3>
        <div style={{ display: 'grid', gap: '8px', fontSize: '14px', color: COLORS.TEXT_SECONDARY }}>
          <div>• {STRINGS.HISTORY_INFO_1}</div>
          <div>• {STRINGS.HISTORY_INFO_2}</div>
          <div>• {STRINGS.HISTORY_INFO_3}</div>
          <div>• {STRINGS.HISTORY_INFO_4}</div>
        </div>
      </div>

      <TaskDetailsModal
        task={selectedTask}
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
      />
    </div>
  );
};

export default HistoryPage;
