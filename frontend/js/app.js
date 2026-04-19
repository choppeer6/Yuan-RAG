/**
 * Yuan-RAG 企业级知识管理平台 — 前端逻辑
 * SPA 路由、文件上传、搜索、问答
 */

const API_BASE = '';

// ==================== 路由管理 ====================
const pages = { upload: '文件管理', search: '知识检索', chat: '智能问答' };

function navigate(page) {
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    const target = document.getElementById(`page-${page}`);
    const nav = document.getElementById(`nav-${page}`);
    if (target) target.classList.add('active');
    if (nav) nav.classList.add('active');
    document.getElementById('page-title').textContent = pages[page] || '';
    if (page === 'upload') loadFiles();
}

function initRouter() {
    const hash = window.location.hash.slice(1) || 'upload';
    navigate(hash);
    window.addEventListener('hashchange', () => navigate(window.location.hash.slice(1) || 'upload'));
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            const page = item.dataset.page;
            window.location.hash = page;
        });
    });
}

// ==================== Toast 通知 ====================
function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    const icons = { success: '✅', error: '❌', info: 'ℹ️' };
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `<span>${icons[type] || ''}</span><span>${message}</span>`;
    container.appendChild(toast);
    setTimeout(() => { toast.style.opacity = '0'; setTimeout(() => toast.remove(), 300); }, 3500);
}

// ==================== 知识库统计 ====================
async function loadStats() {
    try {
        const res = await fetch(`${API_BASE}/api/knowledge/stats`);
        const data = await res.json();
        document.getElementById('stat-files').textContent = data.total_files || 0;
        document.getElementById('stat-chunks').textContent = data.total_chunks || 0;
        document.getElementById('stat-storage').textContent = data.storage_size || '0 B';
    } catch (e) { console.warn('加载统计失败:', e); }
}

// ==================== 文件管理 ====================
async function loadFiles() {
    try {
        const res = await fetch(`${API_BASE}/api/files`);
        const data = await res.json();
        renderFileList(data.files || []);
        loadStats();
    } catch (e) { console.warn('加载文件列表失败:', e); }
}

function renderFileList(files) {
    const container = document.getElementById('file-list');
    const empty = document.getElementById('empty-files');
    if (!files.length) { container.innerHTML = ''; container.appendChild(empty); empty.style.display = 'flex'; return; }
    container.innerHTML = files.map(f => {
        const ext = f.file_type || 'txt';
        const size = formatSize(f.file_size);
        const time = new Date(f.upload_time).toLocaleString('zh-CN');
        const statusClass = f.status === 'completed' ? 'completed' : f.status === 'failed' ? 'failed' : 'processing';
        const statusText = { completed: '已完成', failed: '失败', uploading: '上传中', parsing: '解析中', vectorizing: '向量化中' }[f.status] || f.status;
        return `<div class="file-item">
            <div class="file-icon ${ext}">${ext}</div>
            <div class="file-info">
                <div class="file-name" title="${f.filename}">${f.filename}</div>
                <div class="file-meta">
                    <span>${size}</span><span>${f.chunk_count || 0} 个文本块</span><span>${time}</span>
                </div>
            </div>
            <div class="file-status"><span class="status-dot ${statusClass}"></span><span style="font-size:0.8rem;color:var(--text-muted)">${statusText}</span></div>
            <div class="file-actions">
                <button class="btn btn-ghost btn-sm" onclick="deleteFile('${f.file_id}','${f.filename}')" title="删除">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
                </button>
            </div>
        </div>`;
    }).join('');
}

function formatSize(bytes) {
    if (!bytes) return '0 B';
    const units = ['B', 'KB', 'MB', 'GB'];
    let i = 0;
    let size = bytes;
    while (size >= 1024 && i < units.length - 1) { size /= 1024; i++; }
    return `${size.toFixed(1)} ${units[i]}`;
}

async function uploadFiles(fileList) {
    if (!fileList.length) return;
    const progressDiv = document.getElementById('upload-progress');
    const progressFill = document.getElementById('progress-fill');
    const progressText = document.getElementById('progress-text');
    progressDiv.style.display = 'block';
    progressFill.style.width = '10%';
    progressText.textContent = `正在上传 ${fileList.length} 个文件...`;

    const formData = new FormData();
    for (const f of fileList) formData.append('files', f);

    try {
        progressFill.style.width = '40%';
        progressText.textContent = '正在解析和向量化...';
        const res = await fetch(`${API_BASE}/api/upload`, { method: 'POST', body: formData });
        const data = await res.json();
        progressFill.style.width = '100%';
        progressText.textContent = data.message || '上传完成';
        showToast(data.message || '上传完成', data.success ? 'success' : 'error');
        setTimeout(() => { progressDiv.style.display = 'none'; progressFill.style.width = '0%'; }, 2000);
        loadFiles();
    } catch (e) {
        progressFill.style.width = '100%';
        progressText.textContent = '上传失败';
        showToast('上传失败: ' + e.message, 'error');
        setTimeout(() => { progressDiv.style.display = 'none'; }, 2000);
    }
}

async function deleteFile(fileId, filename) {
    if (!confirm(`确定要删除文件 "${filename}" 吗？\n文件及其向量数据将被永久删除。`)) return;
    try {
        const res = await fetch(`${API_BASE}/api/files/${fileId}`, { method: 'DELETE' });
        const data = await res.json();
        showToast(data.message, data.success ? 'success' : 'error');
        loadFiles();
    } catch (e) { showToast('删除失败: ' + e.message, 'error'); }
}

async function resetKnowledgeBase() {
    if (!confirm('⚠️ 确定要重置知识库吗？\n\n此操作将删除所有已上传的文件和向量数据，且不可恢复！')) return;
    try {
        const res = await fetch(`${API_BASE}/api/knowledge/reset`, { method: 'DELETE' });
        const data = await res.json();
        showToast(data.message, data.success ? 'success' : 'error');
        loadFiles();
    } catch (e) { showToast('重置失败: ' + e.message, 'error'); }
}

// ==================== 搜索 ====================
let searchTimeout = null;

async function performSearch() {
    const query = document.getElementById('search-input').value.trim();
    if (!query) return;
    const container = document.getElementById('search-results');
    container.innerHTML = '<div class="empty-state"><div class="typing-indicator"><div class="typing-dot"></div><div class="typing-dot"></div><div class="typing-dot"></div></div><p>正在搜索...</p></div>';
    try {
        const res = await fetch(`${API_BASE}/api/knowledge/search`, {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query, top_k: 8 }),
        });
        const data = await res.json();
        renderSearchResults(data);
    } catch (e) { container.innerHTML = `<div class="empty-state"><p>搜索失败: ${e.message}</p></div>`; }
}

function renderSearchResults(data) {
    const container = document.getElementById('search-results');
    if (!data.results || !data.results.length) {
        container.innerHTML = '<div class="empty-state"><p>未找到相关内容</p><p class="text-muted">请尝试其他关键词</p></div>';
        return;
    }
    container.innerHTML = data.results.map((r, i) => {
        const pageInfo = r.page ? ` · 第${r.page}页` : '';
        const scorePercent = (r.score * 100).toFixed(0);
        return `<div class="result-card">
            <div class="result-header">
                <span class="result-source"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><polyline points="13 2 13 9 20 9"/></svg>${r.source}${pageInfo}</span>
                <span class="result-score">${scorePercent}% 相关</span>
            </div>
            <div class="result-content">${escapeHtml(r.content)}</div>
        </div>`;
    }).join('');
}

// ==================== 聊天问答 ====================
let chatHistory = [];

async function sendMessage() {
    const input = document.getElementById('chat-input');
    const question = input.value.trim();
    if (!question) return;
    input.value = '';
    input.style.height = 'auto';

    const messagesDiv = document.getElementById('chat-messages');
    // 清除欢迎消息
    const welcome = messagesDiv.querySelector('.welcome-message');
    if (welcome) welcome.remove();

    // 添加用户消息
    appendMessage('user', question);

    // 添加加载指示
    const loadingId = 'loading-' + Date.now();
    messagesDiv.insertAdjacentHTML('beforeend', `<div class="message assistant" id="${loadingId}">
        <div class="message-avatar">AI</div>
        <div class="message-body"><div class="message-content"><div class="typing-indicator"><div class="typing-dot"></div><div class="typing-dot"></div><div class="typing-dot"></div></div></div></div>
    </div>`);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;

    try {
        const res = await fetch(`${API_BASE}/api/chat`, {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question, top_k: 5 }),
        });
        const data = await res.json();
        // 移除加载指示
        const loading = document.getElementById(loadingId);
        if (loading) loading.remove();

        if (res.ok) {
            appendMessage('assistant', data.answer, data.sources);
        } else {
            appendMessage('assistant', `⚠️ 出错了: ${data.detail || '未知错误'}`);
        }
    } catch (e) {
        const loading = document.getElementById(loadingId);
        if (loading) loading.remove();
        appendMessage('assistant', `⚠️ 请求失败: ${e.message}`);
    }
    loadStats();
}

function appendMessage(role, content, sources = []) {
    const messagesDiv = document.getElementById('chat-messages');
    const avatar = role === 'user' ? 'Y' : 'AI';
    let sourcesHtml = '';
    if (sources && sources.length) {
        const items = sources.map(s => {
            const pg = s.page ? ` · 第${s.page}页` : '';
            return `<div class="source-item">${s.source}${pg} (${(s.score * 100).toFixed(0)}%)</div>`;
        }).join('');
        sourcesHtml = `<div class="message-sources"><div class="sources-title">📚 引用来源</div>${items}</div>`;
    }
    const formattedContent = role === 'assistant' ? formatMarkdown(content) : escapeHtml(content);
    messagesDiv.insertAdjacentHTML('beforeend', `<div class="message ${role}">
        <div class="message-avatar">${avatar}</div>
        <div class="message-body"><div class="message-content">${formattedContent}</div>${sourcesHtml}</div>
    </div>`);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

function askQuestion(q) {
    document.getElementById('chat-input').value = q;
    window.location.hash = 'chat';
    setTimeout(() => sendMessage(), 300);
}

// ==================== 工具函数 ====================
function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}

function formatMarkdown(text) {
    if (!text) return '';
    let html = escapeHtml(text);
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    html = html.replace(/`([^`]+)`/g, '<code>$1</code>');
    html = html.replace(/^### (.+)$/gm, '<h4>$1</h4>');
    html = html.replace(/^## (.+)$/gm, '<h3>$1</h3>');
    html = html.replace(/^# (.+)$/gm, '<h2>$1</h2>');
    // 列表
    html = html.replace(/^[\-\*] (.+)$/gm, '<li>$1</li>');
    html = html.replace(/(<li>.*<\/li>\n?)+/g, '<ul>$&</ul>');
    html = html.replace(/^\d+\. (.+)$/gm, '<li>$1</li>');
    // 段落
    html = html.replace(/\n\n/g, '</p><p>');
    html = html.replace(/\n/g, '<br>');
    html = '<p>' + html + '</p>';
    html = html.replace(/<p><\/p>/g, '');
    return html;
}

// ==================== 初始化 ====================
document.addEventListener('DOMContentLoaded', () => {
    initRouter();
    loadStats();

    // 文件上传事件
    const uploadZone = document.getElementById('upload-zone');
    const fileInput = document.getElementById('file-input');
    document.getElementById('btn-select-files').addEventListener('click', () => fileInput.click());
    fileInput.addEventListener('change', (e) => { if (e.target.files.length) uploadFiles(e.target.files); e.target.value = ''; });
    uploadZone.addEventListener('dragover', (e) => { e.preventDefault(); uploadZone.classList.add('dragover'); });
    uploadZone.addEventListener('dragleave', () => uploadZone.classList.remove('dragover'));
    uploadZone.addEventListener('drop', (e) => { e.preventDefault(); uploadZone.classList.remove('dragover'); if (e.dataTransfer.files.length) uploadFiles(e.dataTransfer.files); });

    // 搜索事件
    document.getElementById('btn-search').addEventListener('click', performSearch);
    document.getElementById('search-input').addEventListener('keypress', (e) => { if (e.key === 'Enter') performSearch(); });

    // 聊天事件
    const chatInput = document.getElementById('chat-input');
    document.getElementById('btn-send').addEventListener('click', sendMessage);
    chatInput.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); } });
    chatInput.addEventListener('input', () => { chatInput.style.height = 'auto'; chatInput.style.height = Math.min(chatInput.scrollHeight, 120) + 'px'; });

    // 刷新按钮
    document.getElementById('btn-refresh').addEventListener('click', () => { loadStats(); loadFiles(); showToast('已刷新', 'info'); });

    // 重置知识库
    document.getElementById('btn-reset-kb').addEventListener('click', resetKnowledgeBase);

    // 移动端菜单
    document.getElementById('menu-toggle').addEventListener('click', () => document.getElementById('sidebar').classList.toggle('open'));
});
