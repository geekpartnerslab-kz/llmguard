import { useEffect, useState } from 'react';
import {
  Table, Switch, Select, Slider, Card, Button, Tag, Input, Space, message, Spin, Typography, Divider,
} from 'antd';
import { SaveOutlined, PlusOutlined } from '@ant-design/icons';
import { useConfigStore } from '../store/useConfigStore';
import type { PiiCategoryConfig } from '../types';

const STRATEGY_OPTIONS = [
  { value: 'replace', label: 'Замена (маска)' },
  { value: 'faker', label: 'Faker (подмена)' },
  { value: 'hash', label: 'Хеширование' },
];

export default function PiiSettings() {
  const { piiSettings, piiLoading, loadPiiSettings, savePiiSettings } = useConfigStore();
  const [categories, setCategories] = useState<PiiCategoryConfig[]>([]);
  const [whitelist, setWhitelist] = useState<string[]>([]);
  const [blacklist, setBlacklist] = useState<string[]>([]);
  const [whitelistInput, setWhitelistInput] = useState('');
  const [blacklistInput, setBlacklistInput] = useState('');
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    loadPiiSettings();
  }, [loadPiiSettings]);

  useEffect(() => {
    if (piiSettings) {
      setCategories(piiSettings.categories.map((c) => ({ ...c })));
      setWhitelist([...piiSettings.whitelist]);
      setBlacklist([...piiSettings.blacklist]);
    }
  }, [piiSettings]);

  const updateCategory = (index: number, field: keyof PiiCategoryConfig, value: unknown) => {
    setCategories((prev) => {
      const next = [...prev];
      next[index] = { ...next[index], [field]: value };
      return next;
    });
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      await savePiiSettings({ categories, whitelist, blacklist });
      message.success('Настройки сохранены');
    } catch {
      message.error('Ошибка при сохранении');
    } finally {
      setSaving(false);
    }
  };

  const addWhitelistItem = () => {
    const val = whitelistInput.trim();
    if (val && !whitelist.includes(val)) {
      setWhitelist([...whitelist, val]);
      setWhitelistInput('');
    }
  };

  const addBlacklistItem = () => {
    const val = blacklistInput.trim();
    if (val && !blacklist.includes(val)) {
      setBlacklist([...blacklist, val]);
      setBlacklistInput('');
    }
  };

  const columns = [
    {
      title: 'Тип сущности',
      dataIndex: 'entity_type',
      key: 'entity_type',
      width: 200,
      render: (val: string) => <Tag>{val}</Tag>,
    },
    {
      title: 'Активно',
      dataIndex: 'enabled',
      key: 'enabled',
      width: 100,
      render: (_: boolean, __: PiiCategoryConfig, index: number) => (
        <Switch
          checked={categories[index]?.enabled}
          onChange={(checked) => updateCategory(index, 'enabled', checked)}
        />
      ),
    },
    {
      title: 'Стратегия',
      dataIndex: 'strategy',
      key: 'strategy',
      width: 200,
      render: (_: string, __: PiiCategoryConfig, index: number) => (
        <Select
          value={categories[index]?.strategy}
          onChange={(val) => updateCategory(index, 'strategy', val)}
          options={STRATEGY_OPTIONS}
          style={{ width: '100%' }}
        />
      ),
    },
    {
      title: 'Порог (threshold)',
      dataIndex: 'threshold',
      key: 'threshold',
      width: 250,
      render: (_: number, __: PiiCategoryConfig, index: number) => (
        <Slider
          min={0}
          max={1}
          step={0.05}
          value={categories[index]?.threshold}
          onChange={(val) => updateCategory(index, 'threshold', val)}
          tooltip={{ formatter: (v) => `${v}` }}
        />
      ),
    },
  ];

  return (
    <Spin spinning={piiLoading}>
      <Card
        title="Категории PII"
        extra={
          <Button type="primary" icon={<SaveOutlined />} onClick={handleSave} loading={saving}>
            Сохранить
          </Button>
        }
      >
        <Table
          dataSource={categories}
          columns={columns}
          rowKey="entity_type"
          pagination={false}
          size="middle"
        />
      </Card>

      <Card title="Белый список (Whitelist)" style={{ marginTop: 16 }}>
        <Typography.Paragraph type="secondary">
          Слова и фразы, которые не будут анонимизированы, даже если распознаны как PII.
        </Typography.Paragraph>
        <Space style={{ marginBottom: 12 }}>
          <Input
            placeholder="Добавить слово..."
            value={whitelistInput}
            onChange={(e) => setWhitelistInput(e.target.value)}
            onPressEnter={addWhitelistItem}
            style={{ width: 300 }}
          />
          <Button icon={<PlusOutlined />} onClick={addWhitelistItem}>
            Добавить
          </Button>
        </Space>
        <div>
          {whitelist.map((item) => (
            <Tag
              key={item}
              closable
              onClose={() => setWhitelist(whitelist.filter((w) => w !== item))}
              style={{ marginBottom: 4 }}
            >
              {item}
            </Tag>
          ))}
        </div>
      </Card>

      <Divider />

      <Card title="Черный список (Blacklist)">
        <Typography.Paragraph type="secondary">
          Слова и фразы, которые всегда будут анонимизированы, даже при низком score.
        </Typography.Paragraph>
        <Space style={{ marginBottom: 12 }}>
          <Input
            placeholder="Добавить слово..."
            value={blacklistInput}
            onChange={(e) => setBlacklistInput(e.target.value)}
            onPressEnter={addBlacklistItem}
            style={{ width: 300 }}
          />
          <Button icon={<PlusOutlined />} onClick={addBlacklistItem}>
            Добавить
          </Button>
        </Space>
        <div>
          {blacklist.map((item) => (
            <Tag
              key={item}
              closable
              color="red"
              onClose={() => setBlacklist(blacklist.filter((b) => b !== item))}
              style={{ marginBottom: 4 }}
            >
              {item}
            </Tag>
          ))}
        </div>
      </Card>
    </Spin>
  );
}
