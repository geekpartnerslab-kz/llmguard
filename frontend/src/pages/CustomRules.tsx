import { useEffect, useState } from 'react';
import {
  Table, Button, Modal, Form, Input, Slider, Switch, Space, Tag, message, Card, Popconfirm,
  Typography, Divider, Alert,
} from 'antd';
import { PlusOutlined, EditOutlined, DeleteOutlined, ExperimentOutlined } from '@ant-design/icons';
import { useConfigStore } from '../store/useConfigStore';
import type { CustomRule } from '../types';

export default function CustomRules() {
  const { rules, rulesLoading, loadRules, addRule, editRule, removeRule } = useConfigStore();
  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState<CustomRule | null>(null);
  const [form] = Form.useForm();

  // Test section
  const [testText, setTestText] = useState('');
  const [testPattern, setTestPattern] = useState('');
  const [testResults, setTestResults] = useState<{ start: number; end: number; match: string }[]>([]);

  useEffect(() => {
    loadRules();
  }, [loadRules]);

  const openCreate = () => {
    setEditing(null);
    form.resetFields();
    form.setFieldsValue({ score: 0.7, enabled: true, context_words: [] });
    setModalOpen(true);
  };

  const openEdit = (rule: CustomRule) => {
    setEditing(rule);
    form.setFieldsValue({
      ...rule,
      context_words_str: rule.context_words.join(', '),
    });
    setModalOpen(true);
  };

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields();
      const contextWords = values.context_words_str
        ? values.context_words_str.split(',').map((s: string) => s.trim()).filter(Boolean)
        : [];

      const ruleData = {
        name: values.name,
        entity_type: values.entity_type,
        regex_pattern: values.regex_pattern,
        context_words: contextWords,
        score: values.score,
        enabled: values.enabled,
      };

      if (editing?.id) {
        await editRule(editing.id, ruleData);
        message.success('Правило обновлено');
      } else {
        await addRule(ruleData);
        message.success('Правило создано');
      }
      setModalOpen(false);
    } catch {
      // validation error
    }
  };

  const handleDelete = async (id: string) => {
    await removeRule(id);
    message.success('Правило удалено');
  };

  const runTest = () => {
    if (!testPattern || !testText) return;
    try {
      const regex = new RegExp(testPattern, 'gi');
      const matches: { start: number; end: number; match: string }[] = [];
      let m;
      while ((m = regex.exec(testText)) !== null) {
        matches.push({ start: m.index, end: m.index + m[0].length, match: m[0] });
      }
      setTestResults(matches);
    } catch {
      message.error('Некорректное регулярное выражение');
      setTestResults([]);
    }
  };

  const renderHighlightedTest = () => {
    if (!testText) return null;
    if (testResults.length === 0) {
      return <Typography.Text>{testText}</Typography.Text>;
    }

    const segments: React.ReactNode[] = [];
    let lastEnd = 0;
    testResults.forEach((r, i) => {
      if (r.start > lastEnd) {
        segments.push(<span key={`t-${i}`}>{testText.slice(lastEnd, r.start)}</span>);
      }
      segments.push(
        <span
          key={`m-${i}`}
          style={{ background: '#fadb14', padding: '2px 4px', borderRadius: 3, fontWeight: 600 }}
        >
          {r.match}
        </span>,
      );
      lastEnd = r.end;
    });
    if (lastEnd < testText.length) {
      segments.push(<span key="tail">{testText.slice(lastEnd)}</span>);
    }
    return <div style={{ whiteSpace: 'pre-wrap', lineHeight: 2 }}>{segments}</div>;
  };

  const columns = [
    { title: 'Название', dataIndex: 'name', key: 'name' },
    {
      title: 'Тип сущности',
      dataIndex: 'entity_type',
      key: 'entity_type',
      render: (v: string) => <Tag color="blue">{v}</Tag>,
    },
    {
      title: 'Regex',
      dataIndex: 'regex_pattern',
      key: 'regex_pattern',
      ellipsis: true,
      render: (v: string) => <Typography.Text code>{v}</Typography.Text>,
    },
    {
      title: 'Score',
      dataIndex: 'score',
      key: 'score',
      width: 80,
      render: (v: number) => v.toFixed(2),
    },
    {
      title: 'Активно',
      dataIndex: 'enabled',
      key: 'enabled',
      width: 80,
      render: (v: boolean) => (v ? <Tag color="green">Да</Tag> : <Tag>Нет</Tag>),
    },
    {
      title: 'Действия',
      key: 'actions',
      width: 120,
      render: (_: unknown, record: CustomRule) => (
        <Space>
          <Button icon={<EditOutlined />} size="small" onClick={() => openEdit(record)} />
          <Popconfirm
            title="Удалить правило?"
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
      <Card
        title="Пользовательские правила"
        extra={
          <Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>
            Добавить правило
          </Button>
        }
      >
        <Table
          dataSource={rules}
          columns={columns}
          rowKey="id"
          loading={rulesLoading}
          pagination={false}
          size="middle"
        />
      </Card>

      <Card
        title={
          <Space>
            <ExperimentOutlined />
            Тестирование регулярных выражений
          </Space>
        }
        style={{ marginTop: 16 }}
      >
        <Space direction="vertical" style={{ width: '100%' }} size="middle">
          <Input
            placeholder="Регулярное выражение (например: \d{3}-\d{2}-\d{2})"
            value={testPattern}
            onChange={(e) => setTestPattern(e.target.value)}
            addonBefore="Regex"
          />
          <Input.TextArea
            placeholder="Вставьте текст для проверки..."
            rows={4}
            value={testText}
            onChange={(e) => setTestText(e.target.value)}
          />
          <Button type="primary" onClick={runTest} icon={<ExperimentOutlined />}>
            Проверить
          </Button>
          {testResults.length > 0 && (
            <Alert
              message={`Найдено совпадений: ${testResults.length}`}
              type="success"
              showIcon
            />
          )}
          {testText && testResults.length === 0 && testPattern && (
            <Alert message="Совпадений не найдено" type="info" showIcon />
          )}
          <Divider />
          <Typography.Text type="secondary">Результат:</Typography.Text>
          <div style={{ padding: 12, background: '#fafafa', borderRadius: 6, minHeight: 48 }}>
            {renderHighlightedTest()}
          </div>
        </Space>
      </Card>

      <Modal
        title={editing ? 'Редактировать правило' : 'Новое правило'}
        open={modalOpen}
        onOk={handleSubmit}
        onCancel={() => setModalOpen(false)}
        okText={editing ? 'Сохранить' : 'Создать'}
        cancelText="Отмена"
        width={600}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="name" label="Название" rules={[{ required: true, message: 'Введите название' }]}>
            <Input placeholder="Например: ИНН организации" />
          </Form.Item>
          <Form.Item name="entity_type" label="Тип сущности" rules={[{ required: true, message: 'Введите тип' }]}>
            <Input placeholder="Например: INN_ORG" />
          </Form.Item>
          <Form.Item
            name="regex_pattern"
            label="Регулярное выражение"
            rules={[{ required: true, message: 'Введите regex' }]}
          >
            <Input placeholder="Например: \b\d{10}\b" />
          </Form.Item>
          <Form.Item name="context_words_str" label="Контекстные слова (через запятую)">
            <Input placeholder="инн, налоговый, организация" />
          </Form.Item>
          <Form.Item name="score" label="Score (уверенность)">
            <Slider min={0} max={1} step={0.05} tooltip={{ formatter: (v) => `${v}` }} />
          </Form.Item>
          <Form.Item name="enabled" label="Активно" valuePropName="checked">
            <Switch />
          </Form.Item>
        </Form>
      </Modal>
    </>
  );
}
