# Infrastructure as Code (IaC) Project

🚀 Полная система автоматического развертывания и управления инфраструктурой с использованием Terraform и Ansible.

## 📋 Описание проекта

Этот проект предоставляет комплексную автоматизацию создания, настройки и управления облачной инфраструктурой с использованием современных инструментов Infrastructure as Code. Система включает в себя автоматическое развертывание, конфигурацию серверов, мониторинг, безопасность и CI/CD пайплайны.

## 🏗️ Архитектура

### Основные компоненты:
- **Terraform**: Создание и управление облачными ресурсами AWS
- **Ansible**: Конфигурация и настройка серверов
- **AWS**: Облачная платформа для развертывания
- **Prometheus + Grafana**: Мониторинг и визуализация метрик
- **CloudWatch**: Централизованное логирование
- **GuardDuty + CloudTrail**: Безопасность и аудит
- **GitHub Actions**: CI/CD автоматизация

### Инфраструктура:
- **VPC** с публичными и приватными подсетями
- **EC2** инстансы с Auto Scaling Groups
- **RDS** MySQL база данных
- **S3** хранилище с шифрованием
- **Application Load Balancer** для распределения нагрузки
- **CloudWatch** мониторинг и логирование

## 📁 Структура проекта

```
├── terraform/                    # Terraform конфигурации
│   ├── environments/            # Конфигурации для разных сред
│   │   └── dev/                # Development среда
│   │       ├── main.tf         # Основная конфигурация
│   │       ├── variables.tf    # Переменные
│   │       └── terraform.tfvars.example
│   └── modules/                # Переиспользуемые модули
│       ├── vpc/               # VPC модуль
│       ├── security-groups/   # Security Groups
│       ├── ec2/              # EC2 инстансы
│       ├── rds/              # База данных
│       ├── s3/               # S3 хранилище
│       └── alb/              # Load Balancer
├── ansible/                     # Ansible конфигурации
│   ├── playbooks/             # Основные плейбуки
│   │   ├── setup.yml         # Настройка серверов
│   │   └── deploy.yml        # Развертывание приложений
│   ├── roles/                 # Ansible роли
│   │   ├── common/           # Общие настройки
│   │   ├── nginx/            # Web сервер
│   │   ├── docker/           # Docker
│   │   ├── python_app/       # Python приложение
│   │   ├── monitoring/       # Мониторинг
│   │   ├── prometheus/       # Prometheus
│   │   └── grafana/          # Grafana
│   ├── inventory/            # Инвентаризация хостов
│   └── scripts/              # Скрипты автоматизации
├── security/                   # Конфигурации безопасности
│   ├── iam-policies/         # IAM политики
│   ├── cloudtrail-config.tf  # CloudTrail
│   └── guardduty-config.tf   # GuardDuty
├── ci-cd/                     # CI/CD пайплайны
│   └── .github/workflows/    # GitHub Actions
├── tests/                     # Тесты
│   ├── integration/          # Интеграционные тесты
│   └── unit/                 # Модульные тесты
├── scripts/                   # Скрипты развертывания
│   ├── deploy.sh            # Развертывание
│   └── destroy.sh           # Удаление
└── docs/                     # Документация
```

## 🚀 Быстрый старт

### Предварительные требования

1. **Установите необходимые инструменты:**
   ```bash
   # Terraform
   wget https://releases.hashicorp.com/terraform/1.6.0/terraform_1.6.0_linux_amd64.zip
   unzip terraform_1.6.0_linux_amd64.zip
   sudo mv terraform /usr/local/bin/
   
   # Ansible
   pip3 install ansible==2.15.0
   
   # AWS CLI
   curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
   unzip awscliv2.zip
   sudo ./aws/install
   ```

2. **Настройте AWS credentials:**
   ```bash
   aws configure
   # Введите Access Key ID, Secret Access Key, Region (us-west-2)
   ```

3. **Создайте SSH ключ:**
   ```bash
   ssh-keygen -t rsa -b 4096 -f ~/.ssh/iac-key
   aws ec2 import-key-pair --key-name iac-key --public-key-material fileb://~/.ssh/iac-key.pub
   ```

### Развертывание

1. **Клонируйте репозиторий:**
   ```bash
   git clone <repository-url>
   cd iac-project
   ```

2. **Настройте переменные:**
   ```bash
   cp terraform/environments/dev/terraform.tfvars.example terraform/environments/dev/terraform.tfvars
   # Отредактируйте terraform.tfvars с вашими значениями
   ```

3. **Разверните инфраструктуру:**
   ```bash
   # Автоматическое развертывание
   chmod +x scripts/deploy.sh
   ./scripts/deploy.sh dev
   
   # Или ручное развертывание
   cd terraform/environments/dev
   terraform init
   terraform plan
   terraform apply
   ```

4. **Настройте серверы:**
   ```bash
   cd ansible
   ansible-playbook -i inventory/hosts.yml playbooks/setup.yml --become
   ansible-playbook -i inventory/hosts.yml playbooks/deploy.yml --become
   ```

## 🔧 Конфигурация

### Переменные Terraform

Основные переменные в `terraform/environments/dev/terraform.tfvars`:

```hcl
aws_region = "us-west-2"
environment = "dev"
project_name = "iac-project"

# VPC Configuration
vpc_cidr = "10.0.0.0/16"
private_subnets = ["10.0.1.0/24", "10.0.2.0/24"]
public_subnets = ["10.0.101.0/24", "10.0.102.0/24"]

# EC2 Configuration
instance_type = "t3.micro"
key_name = "iac-key"

# Database Configuration
db_instance_class = "db.t3.micro"
db_name = "iacdb"
db_username = "admin"
db_password = "your-secure-password"
```

### Переменные Ansible

Основные переменные в `ansible/roles/*/vars/main.yml`:

```yaml
environment: "{{ lookup('env', 'ENVIRONMENT') | default('dev') }}"
app_user: "ec2-user"
timezone: "UTC"
```

## 📊 Мониторинг

### Prometheus
- URL: `http://monitoring-server:9090`
- Метрики: CPU, Memory, Disk, Network
- Целевые серверы: Web, App, Database

### Grafana
- URL: `http://monitoring-server:3000`
- Логин: `admin`
- Пароль: `admin123`
- Дашборды: System Overview, Application Metrics

### CloudWatch
- Логи: `/aws/ec2/*`
- Метрики: `IaC/*`
- Алерты: Автоматические уведомления

## 🔒 Безопасность

### Реализованные меры безопасности:
- **Шифрование**: S3, RDS, EBS
- **Сетевые ACL**: Ограничение доступа
- **Security Groups**: Точные правила доступа
- **IAM роли**: Минимальные привилегии
- **CloudTrail**: Аудит всех действий
- **GuardDuty**: Обнаружение угроз
- **VPC**: Изоляция сети

### IAM политики:
- TerraformExecutionRole: Создание ресурсов
- CloudWatchRole: Мониторинг
- CloudTrailRole: Логирование

## 🧪 Тестирование

### Запуск тестов:
```bash
# Модульные тесты
python -m pytest tests/unit/ -v

# Интеграционные тесты
python -m pytest tests/integration/ -v

# Все тесты
python -m pytest tests/ -v
```

### Типы тестов:
- **Unit тесты**: Структура модулей, синтаксис
- **Integration тесты**: Функциональность инфраструктуры
- **Security тесты**: Проверка безопасности
- **Performance тесты**: Нагрузочное тестирование

## 🔄 CI/CD

### GitHub Actions Workflows:

1. **Deploy** (`ci-cd/.github/workflows/deploy.yml`):
   - Terraform Plan/Apply
   - Ansible Configuration
   - Security Scanning
   - Notifications

2. **Test** (`ci-cd/.github/workflows/test.yml`):
   - Terraform Validation
   - Ansible Lint
   - Security Scanning
   - Integration Tests

3. **Destroy** (`ci-cd/.github/workflows/destroy.yml`):
   - Безопасное удаление ресурсов
   - Подтверждение действия

### Триггеры:
- Push в main/develop
- Pull Request
- Manual dispatch
- Scheduled (еженедельно)

## 📈 Масштабирование

### Auto Scaling:
- **Web серверы**: 1-3 инстанса
- **App серверы**: 1-3 инстанса
- **Метрики**: CPU, Memory, Network

### Load Balancing:
- **Application Load Balancer**
- **Health Checks**: HTTP/HTTPS
- **Sticky Sessions**: Не поддерживаются

### База данных:
- **RDS Multi-AZ**: Высокая доступность
- **Backup**: Автоматические снимки
- **Monitoring**: CloudWatch метрики

## 🛠️ Управление

### Команды управления:

```bash
# Развертывание
./scripts/deploy.sh [environment]

# Удаление
./scripts/destroy.sh [environment]

# Проверка статуса
terraform output
ansible-inventory -i ansible/inventory/hosts.yml --list

# Логи
aws logs describe-log-groups --log-group-name-prefix "/aws/ec2/"
```

### Мониторинг команд:
```bash
# Prometheus метрики
curl http://monitoring-server:9090/metrics

# Grafana API
curl -u admin:admin123 http://monitoring-server:3000/api/health

# CloudWatch метрики
aws cloudwatch list-metrics --namespace "IaC"
```

## 📚 Документация

### Дополнительная документация:
- [Terraform AWS Provider](https://registry.terraform.io/providers/hashicorp/aws/latest)
- [Ansible AWS Collection](https://docs.ansible.com/ansible/latest/collections/amazon/aws/)
- [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/)

### Полезные ссылки:
- [Terraform Best Practices](https://www.terraform.io/docs/cloud/guides/recommended-practices/)
- [Ansible Best Practices](https://docs.ansible.com/ansible/latest/user_guide/playbooks_best_practices.html)
- [AWS Security Best Practices](https://aws.amazon.com/security/security-resources/)

## 🤝 Вклад в проект

1. Fork репозитория
2. Создайте feature branch
3. Внесите изменения
4. Добавьте тесты
5. Создайте Pull Request

## 📄 Лицензия

MIT License - см. файл [LICENSE](LICENSE)

## 📞 Поддержка

- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-repo/discussions)
- **Email**: support@your-domain.com

---

**Создано с ❤️ для автоматизации инфраструктуры**
