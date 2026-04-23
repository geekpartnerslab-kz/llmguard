import { useEffect, useState, useCallback } from 'react';
import {
  Table, Tag, Card, Button, Space, Typography, Descriptions, Spin,
} from 'antd';
import { ReloadOutlined, DownloadOutlined, ExpandOutlined } from '@ant-design/icons';
import { fetchLogs, getLogsExportUrl } from '../api/client';
import type { LogEntry, LogsResponse, EntityFound } from '../types';

export default function Monitoring() {
  const [data, setData] = useState<LogsResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);
  const [expandedKeys, setExpandedKeys] = useState<string[]>([]);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fetchLogs(page, pageSize);
      setData(res);
    } catch {
      // ignore
    } finally {
      setLoading(false);
    }
  }, [page, pageSize]);

  useEffect(() => {
    load();
  }, [load]);

  const columns = [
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
      width: 120,
      render: (entities: EntityFound[]) => {
        const count = entities?.length || 0;
        return count > 0 ? <Tag color="orange">{count}</Tag> : <Tag>0</Tag>;
      },
    },
    {
      title: 'Эндпоинт',
      dataIndex: 'endpoint_name',
      key: 'endpoint',
      ellipsis: true,
      render: (v: string) => v || <Typography.Text type="secondary">--</Typography.Text>,
    },
    {
      title: '',
      key: 'expand',
      width: 50,
      render: (_: unknown, record: LogEntry) => (
        <Button
          type="text"
          icon={<ExpandOutlined />}
          size="small"
          onClick={() => {
            setExpandedKeys((prev) =>
              prev.includes(record.id)
                ? prev.filter((k) => k !== record.id)
                : [...prev, record.id],
            );
          }}
        />
      ),
    },
  ];

  const expandedRowRender = (record: LogEntry) => (
    <Descriptions bordered size="small" column={1}>
      <Descriptions.Item label="Оригинальный текст">
        <Typography.Paragraph
          style={{ whiteSpace: 'pre-wrap', margin: 0, maxHeight: 200, overflow: 'auto' }}
          copyable
        >
          {record.original_text || '--'}
        </Typography.Paragraph>
      </Descriptions.Item>
      <Descriptions.Item label="Анонимизированный текст">
        <Typography.Paragraph
          style={{ whiteSpace: 'pre-wrap', margin: 0, maxHeight: 200, overflow: 'auto' }}
          copyable
        >
          {record.anonymized_text || '--'}
        </Typography.Paragraph>
      </Descriptions.Item>
      <Descriptions.Item label="Ответ LLM">
        <Typography.Paragraph
          style={{ whiteSpace: 'pre-wrap', margin: 0, maxHeight: 200, overflow: 'auto' }}
          copyable
        >
          {record.llm_response || '--'}
        </Typography.Paragraph>
      </Descriptions.Item>
      <Descriptions.Item label="Деанонимизированный ответ">
        <Typography.Paragraph
          style={{ whiteSpace: 'pre-wrap', margin: 0, maxHeight: 200, overflow: 'auto' }}
          copyable
        >
          {record.deanonymized_response || '--'}
        </Typography.Paragraph>
      </Descriptions.Item>
      <Descriptions.Item label="Найденные сущности">
        {record.entities_found?.length > 0 ? (
          <Space wrap>
            {record.entities_found.map((e, i) => (
              <Tag key={i} color="blue">
                {e.entity_type || JSON.stringify(e)}
                {e.original_value ? `: ${e.original_value}` : ''}
              </Tag>
            ))}
          </Space>
        ) : (
          '--'
        )}
      </Descriptions.Item>
    </Descriptions>
  );

  return (
    <Card
      title="Журнал запросов"
      extra={
        <Space>
          <Button icon={<ReloadOutlined />} onClick={load} loading={loading}>
            Обновить
          </Button>
          <Button
            icon={<DownloadOutlined />}
            href={getLogsExportUrl()}
            target="_blank"
          >
            Экспорт CSV
          </Button>
        </Space>
      }
    >
      <Spin spinning={loading}>
        <Table
          dataSource={data?.items || []}
          columns={columns}
          rowKey="id"
          size="middle"
          expandable={{
            expandedRowKeys: expandedKeys,
            expandedRowRender,
            expandIcon: () => null,
          }}
          pagination={{
            current: page,
            pageSize,
            total: data?.total || 0,
            showSizeChanger: true,
            showTotal: (total) => `Всего: ${total}`,
            onChange: (p, ps) => {
              setPage(p);
              setPageSize(ps);
            },
          }}
        />
      </Spin>
    </Card>
  );
}
