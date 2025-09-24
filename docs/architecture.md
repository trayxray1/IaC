# Архитектура системы

## Общая схема

```
┌─────────────────────────────────────────────────────────────────┐
│                        Internet Gateway                        │
└─────────────────────┬───────────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────────┐
│                    Application Load Balancer                    │
│                    (ALB) - Port 80/443                         │
└─────────────────────┬───────────────────────────────────────────┘
                      │
        ┌─────────────┼─────────────┐
        │             │             │
┌───────▼───────┐ ┌───▼───────┐ ┌───▼───────┐
│  Web Servers  │ │ App Servers│ │Monitoring │
│  (Public)     │ │ (Private) │ │  Server   │
│  - Nginx      │ │ - Python  │ │ - Prometheus│
│  - Auto Scale │ │ - Docker  │ │ - Grafana │
│  - Health Chk │ │ - Auto Scale│ │ - ELK    │
└───────────────┘ └───────────┘ └───────────┘
        │             │             │
        └─────────────┼─────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────────┐
│                    Database Layer                               │
│                    - RDS MySQL                                 │
│                    - Multi-AZ                                  │
│                    - Encrypted                                 │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    Storage Layer                                │
│                    - S3 Buckets                                │
│                    - Encrypted                                 │
│                    - Versioning                                │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    Security & Monitoring                       │
│                    - CloudTrail                                │
│                    - GuardDuty                                 │
│                    - CloudWatch                                │
│                    - IAM Roles                                 │
└─────────────────────────────────────────────────────────────────┘
```

## Компоненты инфраструктуры

### 1. Сетевой уровень
- **VPC**: Изолированная виртуальная сеть
- **Public Subnets**: Для веб-серверов и ALB
- **Private Subnets**: Для приложений и базы данных
- **NAT Gateway**: Исходящий интернет-трафик из приватных подсетей
- **Internet Gateway**: Входящий трафик из интернета

### 2. Вычислительный уровень
- **Web Servers**: Nginx веб-серверы с Auto Scaling
- **App Servers**: Python приложения с Docker
- **Monitoring Server**: Prometheus, Grafana, ELK Stack

### 3. База данных
- **RDS MySQL**: Управляемая база данных
- **Multi-AZ**: Высокая доступность
- **Encryption**: Шифрование данных

### 4. Хранилище
- **S3 Buckets**: Объектное хранилище
- **Encryption**: Шифрование на стороне сервера
- **Versioning**: Версионирование объектов

### 5. Безопасность
- **Security Groups**: Сетевые правила доступа
- **IAM Roles**: Управление доступом
- **CloudTrail**: Аудит действий
- **GuardDuty**: Обнаружение угроз

### 6. Мониторинг
- **CloudWatch**: Метрики и логи AWS
- **Prometheus**: Сбор метрик приложений
- **Grafana**: Визуализация метрик
- **ELK Stack**: Централизованное логирование

## Потоки данных

### 1. Пользовательский трафик
```
Internet → IGW → ALB → Web Servers → App Servers → Database
```

### 2. Мониторинг
```
Servers → CloudWatch Agent → CloudWatch
Servers → Prometheus → Grafana
```

### 3. Логирование
```
Applications → CloudWatch Logs
Applications → ELK Stack
```

### 4. Безопасность
```
API Calls → CloudTrail → S3
Threats → GuardDuty → CloudWatch
```

## Масштабирование

### Горизонтальное масштабирование
- **Auto Scaling Groups**: Автоматическое добавление/удаление инстансов
- **Load Balancer**: Распределение нагрузки между инстансами
- **Multi-AZ**: Размещение в разных зонах доступности

### Вертикальное масштабирование
- **Instance Types**: Изменение типа инстанса
- **RDS Scaling**: Увеличение ресурсов базы данных
- **Storage Scaling**: Увеличение объема хранилища

## Безопасность

### Сетевая безопасность
- **VPC**: Изоляция сети
- **Security Groups**: Точные правила доступа
- **NACLs**: Дополнительная защита подсетей

### Шифрование
- **In Transit**: TLS/SSL для передачи данных
- **At Rest**: Шифрование хранимых данных
- **KMS**: Управление ключами шифрования

### Аудит и мониторинг
- **CloudTrail**: Логирование всех API вызовов
- **GuardDuty**: Обнаружение угроз
- **CloudWatch**: Мониторинг и алерты

## Резервное копирование

### База данных
- **Automated Backups**: Ежедневные автоматические снимки
- **Point-in-Time Recovery**: Восстановление на любой момент времени
- **Multi-AZ**: Синхронная репликация

### Приложения
- **Code Repository**: Git для версионирования кода
- **Infrastructure as Code**: Terraform для воспроизводимости
- **Configuration Management**: Ansible для конфигурации

## Восстановление после сбоев

### RTO (Recovery Time Objective)
- **Web/App Servers**: 5-10 минут (Auto Scaling)
- **Database**: 1-2 минуты (Multi-AZ)
- **Load Balancer**: < 1 минуты (AWS managed)

### RPO (Recovery Point Objective)
- **Database**: < 5 минут (Multi-AZ)
- **Applications**: < 1 минуты (Auto Scaling)
- **Configuration**: 0 (Infrastructure as Code)

## Стоимость

### Оптимизация затрат
- **Spot Instances**: Для не критичных рабочих нагрузок
- **Reserved Instances**: Для стабильных нагрузок
- **Auto Scaling**: Платите только за используемые ресурсы
- **S3 Lifecycle**: Автоматическое перемещение старых данных

### Мониторинг затрат
- **Cost Explorer**: Анализ затрат
- **Billing Alerts**: Уведомления о превышении бюджета
- **Resource Tagging**: Отслеживание затрат по проектам
