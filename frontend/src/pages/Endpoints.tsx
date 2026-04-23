import { useEffect, useState } from 'react';
import {
  Table, Button, Modal, Form, Input, InputNumber, Switch, Space, Tag, message,
  Card, Popconfirm, Typography, Spin, Alert,
} from 'antd';
import {
  PlusOutlined, EditOutlined, DeleteOutlined, ThunderboltOutlined, CheckCircleOutlined,
  CloseCircleOutlined,
} from '@ant-design/icons';
import { useConfigStore } from '../store/useConfigStore';
import { testEndpoint } from '../api/client';
import type { LlmEndpoint, EndpointTestResult } from '../types';

export default function Endpoints() {
  const { endpoints, endpointsLoading, loadEndpoints, addEndpoint, editEndpoint, removeEndpoint } =
    useConfigStore();
  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState<LlmEndpoint | null>(null);
  const [form] = Form.useForm();
  const [testResult, setTestResult] = useState<EndpointTestResult | null>(null);
  const [testing, setTesting] = useState<string | null>(null);

  useEffect(() => {
    loadEndpoints();
  }, [loadEndpoints]);

  const openCreate = () => {
    setEditing(null);
    form.resetFields();
    form.setFieldsValue({ max_tokens: 4096, is_active: false });
    setModalOpen(true);
  };

  const openEdit = (ep: LlmEndpoint) => {
    setEditing(ep);
    form.setFieldsValue({
      name: ep.name,
      url: ep.url,
      api_key: '',
      default_model: ep.default_model,
      max_tokens: ep.max_tokens,
      is_active: ep.is_active,
    });
    setModalOpen(true);
  };

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields();
      const epData = {
        name: values.name,
        url: values.url,
        api_key: values.api_key || '',
        default_model: values.default_model || '',
        max_tokens: values.max_tokens || 4096,
        is_active: values.is_active || false,
      };

      if (editing?.id) {
        await editEndpoint(editing.id, epData);
        message.success('Эндпоинт обновлен');
      } else {
        await addEndpoint(epData);
        message.success('Эндпоинт создан');
      }
      setModalOpen(false);
    } catch {
      // validation
    }
  };

  const handleDelete = async (id: string) => {
    await removeEndpoint(id);
    message.success('Эндпоинт удален');
  };

  const handleTest = async (id: string) => {
    setTesting(id);
    setTestResult(null);
    try {
      const result = await testEndpoint(id);
      setTestResult(result);
      if (result.success) {
        message.success(`Соединение успешно (${result.latency_ms}мс)`);
      } else {
        message.error(`Ошибка: ${result.message}`);
      }
    } catch {
      message.error('Ошибка тестирования');
    } finally {
      setTesting(null);
    }
  };

  const columns = [
    { title: 'Название', dataIndex: 'name', key: 'name' },
    {
      title: 'URL',
      dataIndex: 'url',
      key: 'url',
      ellipsis: true,
      render: (v: string) => <Typography.Text copyable={{ text: v }}>{v}</Typography.Text>,
    },
    {
      title: 'Модель',
      dataIndex: 'default_model',
      key: 'default_model',
      render: (v: string) => v || <Typography.Text type="secondary">--</Typography.Text>,
    },
    {
      title: 'Max Tokens',
      dataIndex: 'max_tokens',
      key: 'max_tokens',
      width: 110,
    },
    {
      title: 'API Key',
      dataIndex: 'api_key',
      key: 'api_key',
      width: 120,
      render: (v: string) => <Typography.Text type="secondary">{v}</Typography.Text>,
    },
    {
      title: 'Активен',
      dataIndex: 'is_active',
      key: 'is_active',
      width: 100,
      render: (v: boolean) =>
        v ? (
          <Tag icon={<CheckCircleOutlined />} color="success">
            Да
          </Tag>
        ) : (
          <Tag icon={<CloseCircleOutlined />} color="default">
            Нет
          </Tag>
        ),
    },
    {
      title: 'Действия',
      key: 'actions',
      width: 170,
      render: (_: unknown, record: LlmEndpoint) => (
        <Space>
          <Button
            icon={<ThunderboltOutlined />}
            size="small"
            loading={testing === record.id}
            onClick={() => record.id && handleTest(record.id)}
          >
            Тест
          </Button>
          <Button icon={<EditOutlined />} size="small" onClick={() => openEdit(record)} />
          <Popconfirm
            title="Удалить эндпоинт?"
            onConfirm={() => record.id && handleDelete(record.id)}
          >
            <Button icon={<DeleteOutlined />} size="small" danger />
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <>
      {testResult && (
        <Alert
          message={testResult.success ? 'Тест пройден' : 'Тест не пройден'}
          description={`${testResult.message}${testResult.latency_ms ? ` | Задержка: ${testResult.latency_ms}мс` : ''}`}
          type={testResult.success ? 'success' : 'error'}
          showIcon
          closable
          onClose={() => setTestResult(null)}
          style={{ marginBottom: 16 }}
        />
      )}

      <Card
        title="LLM Эндпоинты"
        extra={
          <Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>
            Добавить эндпоинт
          </Button>
        }
      >
        <Spin spinning={endpointsLoading}>
          <Table
            dataSource={endpoints}
            columns={columns}
            rowKey="id"
            pagination={false}
            size="middle"
          />
        </Spin>
      </Card>

      <Modal
        title={editing ? 'Редактировать эндпоинт' : 'Новый эндпоинт'}
        open={modalOpen}
        onOk={handleSubmit}
        onCancel={() => setModalOpen(false)}
        okText={editing ? 'Сохранить' : 'Создать'}
        cancelText="Отмена"
        width={600}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="name" label="Название" rules={[{ required: true, message: 'Введите название' }]}>
            <Input placeholder="Например: OpenAI GPT-4" />
          </Form.Item>
          <Form.Item name="url" label="URL" rules={[{ required: true, message: 'Введите URL' }]}>
            <Input placeholder="https://api.openai.com" />
          </Form.Item>
          <Form.Item name="api_key" label="API Key">
            <Input.Password placeholder={editing ? 'Оставьте пустым, чтобы не менять' : 'sk-...'} />
          </Form.Item>
          <Form.Item name="default_model" label="Модель по умолчанию">
            <Input placeholder="gpt-4" />
          </Form.Item>
          <Form.Item name="max_tokens" label="Max Tokens">
            <InputNumber min={1} max={128000} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="is_active" label="Активный эндпоинт" valuePropName="checked">
            <Switch />
          </Form.Item>
        </Form>
      </Modal>
    </>
  );
}
