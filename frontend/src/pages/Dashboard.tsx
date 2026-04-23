import { useEffect, useState } from 'react';
import { Row, Col, Card, Table, Typography, Spin, Tag } from 'antd';
import {
  FileProtectOutlined,
  EyeOutlined,
  CalendarOutlined,
  ClockCircleOutlined,
} from '@ant-design/icons';
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  LineChart, Line, CartesianGrid, Legend,
} from 'recharts';
import StatsCard from '../components/StatsCard';
import { useConfigStore } from '../store/useConfigStore';
import { fetchStatsHistory, fetchLogs } from '../api/client';
import type { StatsHistoryItem, LogEntry } from '../types';

function formatUptime(seconds: number): string {
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  return `${h}ч ${m}м`;
}

export default function Dashboard() {
  const { stats, statsLoading, loadStats } = useConfigStore();
  const [history, setHistory] = useState<StatsHistoryItem[]>([]);
  const [recentLogs, setRecentLogs] = useState<LogEntry[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadStats();
    setLoading(true);
    Promise.all([
      fetchStatsHistory(24),
      fetchLogs(1, 10),
    ])
      .then(([hist, logs]) => {
        setHistory(hist);
        setRecentLogs(logs.items);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [loadStats]);

  const entitiesByType = stats
    ? Object.entries(stats.entities_by_type).map(([name, value]) => ({ name, value }))
    : [];

  const logColumns = [
    {
      title: 'Время',
      dataIndex: 'timestamp',
      key: 'timestamp',
      width: 180,
      render: (ts: string) => new Date(ts).toLocaleString('ru-RU'),
    },
    {
      title: 'Статус',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status: string) => (
        <Tag color={status === 'success' ? 'green' : 'red'}>{status}</Tag>
      ),
    },
    {
      title: 'Сущности',
      dataIndex: 'entities_found',
      key: 'entities',
      width: 100,
      render: (entities: unknown[]) => entities?.length || 0,
    },
    {
      title: 'Эндпоинт',
      dataIndex: 'endpoint_name',
      key: 'endpoint',
      ellipsis: true,
    },
  ];

  return (
    <Spin spinning={statsLoading || loading}>
      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} lg={6}>
          <StatsCard
            title="Всего запросов"
            value={stats?.total_requests ?? 0}
            prefix={<FileProtectOutlined />}
            valueStyle={{ color: '#1677ff' }}
          />
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <StatsCard
            title="Найдено сущностей"
            value={stats?.total_entities_found ?? 0}
            prefix={<EyeOutlined />}
            valueStyle={{ color: '#fa8c16' }}
          />
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <StatsCard
            title="Запросов сегодня"
            value={stats?.requests_today ?? 0}
            prefix={<CalendarOutlined />}
            valueStyle={{ color: '#52c41a' }}
          />
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <StatsCard
            title="Время работы"
            value={stats ? formatUptime(stats.uptime_seconds) : '0ч 0м'}
            prefix={<ClockCircleOutlined />}
            valueStyle={{ color: '#722ed1' }}
          />
        </Col>
      </Row>

      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col xs={24} lg={12}>
          <Card title="Сущности по типам">
            {entitiesByType.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={entitiesByType}>
                  <XAxis dataKey="name" fontSize={11} angle={-30} textAnchor="end" height={60} />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="value" fill="#1677ff" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <Typography.Text type="secondary">Нет данных</Typography.Text>
            )}
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card title="Запросы за 24 часа">
            {history.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={history}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis
                    dataKey="timestamp"
                    fontSize={11}
                    tickFormatter={(v: string) => {
                      const d = new Date(v);
                      return `${d.getHours()}:${String(d.getMinutes()).padStart(2, '0')}`;
                    }}
                  />
                  <YAxis />
                  <Tooltip
                    labelFormatter={(v: string) => new Date(v).toLocaleString('ru-RU')}
                  />
                  <Legend />
                  <Line type="monotone" dataKey="requests" stroke="#1677ff" name="Запросы" strokeWidth={2} />
                  <Line type="monotone" dataKey="entities" stroke="#fa8c16" name="Сущности" strokeWidth={2} />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <Typography.Text type="secondary">Нет данных</Typography.Text>
            )}
          </Card>
        </Col>
      </Row>

      <Card title="Последние запросы" style={{ marginTop: 16 }}>
        <Table
          dataSource={recentLogs}
          columns={logColumns}
          rowKey="id"
          pagination={false}
          size="small"
        />
      </Card>
    </Spin>
  );
}
