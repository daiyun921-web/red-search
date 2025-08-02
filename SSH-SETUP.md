# 🔑 SSH 密钥配置指南

您遇到了 SSH 公钥认证问题。以下是完整的解决方案：

## 🚀 快速解决方案（推荐）

### 方案一：使用 HTTPS 推送（最简单）

```bash
# 移除 SSH 远程仓库
git remote remove origin

# 添加 HTTPS 远程仓库
git remote add origin https://github.com/daiyun921-web/red-search.git

# 推送代码（会提示输入 GitHub 用户名和密码/token）
git push -u origin main
```

**注意**：如果提示密码错误，您需要使用 GitHub Personal Access Token 而不是密码。

### 方案二：生成 SSH 密钥（一次配置，长期使用）

#### 步骤 1：检查现有 SSH 密钥

```bash
ls -la ~/.ssh
```

如果看到 `id_rsa.pub` 或 `id_ed25519.pub`，说明已有密钥，跳到步骤 3。

#### 步骤 2：生成新的 SSH 密钥

```bash
# 生成 SSH 密钥（推荐使用 ed25519）
ssh-keygen -t ed25519 -C "daiyun921@gmail.com"

# 或者使用 RSA（如果系统不支持 ed25519）
# ssh-keygen -t rsa -b 4096 -C "daiyun921@gmail.com"
```

按提示操作：
- 文件位置：直接按回车（使用默认位置）
- 密码：可以设置密码或直接按回车（不设密码）

#### 步骤 3：启动 SSH 代理并添加密钥

```bash
# 启动 SSH 代理
eval "$(ssh-agent -s)"

# 添加 SSH 密钥到代理
ssh-add ~/.ssh/id_ed25519
# 或者如果使用 RSA：ssh-add ~/.ssh/id_rsa
```

#### 步骤 4：复制公钥到 GitHub

```bash
# 复制公钥到剪贴板
pbcopy < ~/.ssh/id_ed25519.pub
# 或者如果使用 RSA：pbcopy < ~/.ssh/id_rsa.pub
```

#### 步骤 5：在 GitHub 添加 SSH 密钥

1. 打开 [GitHub SSH 设置页面](https://github.com/settings/keys)
2. 点击 "New SSH key"
3. Title：填写 "MacBook" 或其他描述
4. Key：粘贴刚才复制的公钥
5. 点击 "Add SSH key"

#### 步骤 6：测试 SSH 连接

```bash
ssh -T git@github.com
```

如果看到类似 "Hi daiyun921-web! You've successfully authenticated" 的消息，说明配置成功。

#### 步骤 7：推送代码

```bash
git push -u origin main
```

## 🔧 GitHub Personal Access Token 方案

如果选择 HTTPS 方式，需要创建 Personal Access Token：

### 创建 Token

1. 访问 [GitHub Token 设置](https://github.com/settings/tokens)
2. 点击 "Generate new token" → "Generate new token (classic)"
3. 设置：
   - Note：填写 "Red Search Project"
   - Expiration：选择合适的过期时间
   - Scopes：勾选 "repo" 权限
4. 点击 "Generate token"
5. **重要**：复制生成的 token（只显示一次）

### 使用 Token 推送

```bash
# 推送时，用户名使用 GitHub 用户名，密码使用刚才生成的 token
git push -u origin main
```

## 🎯 推荐流程

**对于新手**：使用方案一（HTTPS + Token）
**对于经常使用 Git**：使用方案二（SSH 密钥）

## 🔄 配置 Git 凭据存储（可选）

为了避免每次都输入用户名和密码：

```bash
# 配置 Git 记住凭据
git config --global credential.helper store

# 或者使用 macOS 钥匙串
git config --global credential.helper osxkeychain
```

## 🆘 常见问题

### Q: 推送时提示 "Support for password authentication was removed"
**A**: GitHub 已不支持密码认证，必须使用 Personal Access Token。

### Q: SSH 连接超时
**A**: 可能是网络问题，尝试使用 HTTPS 方式。

### Q: 权限被拒绝
**A**: 检查 SSH 密钥是否正确添加到 GitHub，或使用 HTTPS 方式。

## ✅ 验证推送成功

推送成功后：
1. 访问 https://github.com/daiyun921-web/red-search
2. 确认代码已上传
3. 准备进行云端部署

---

**下一步**：代码推送成功后，就可以使用 Railway 进行云端部署了！