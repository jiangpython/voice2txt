// API Base URL
const API_BASE = '/api';

// State
let currentTranscriptionId = null;
let pollingInterval = null;
let isFileDialogOpen = false;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
});

async function initializeApp() {
    // Load system info
    await loadSystemInfo();

    // Setup event listeners
    setupEventListeners();

    // Load history
    await loadHistory();
}

async function loadSystemInfo() {
    try {
        const response = await fetch(`${API_BASE}/system/info`);
        const data = await response.json();

        const infoEl = document.getElementById('systemInfo');
        infoEl.innerHTML = `
            <span>Whisper: ${data.whisper_model.model_size || 'Not loaded'}</span>
            <span style="margin-left: 1rem;">AI: ${data.default_ai_model}</span>
            <span style="margin-left: 1rem;">可用模型: ${data.available_ai_models.join(', ')}</span>
        `;

        // Update AI model select
        const aiModelSelect = document.getElementById('aiModel');
        aiModelSelect.innerHTML = '';
        data.available_ai_models.forEach(model => {
            const option = document.createElement('option');
            option.value = model;
            option.textContent = getModelDisplayName(model);
            option.selected = model === data.default_ai_model;
            aiModelSelect.appendChild(option);
        });

    } catch (error) {
        console.error('Failed to load system info:', error);
    }
}

function getModelDisplayName(model) {
    const names = {
        'deepseek': 'DeepSeek',
        'qwen': '通义千问',
        'kimi': 'Kimi',
        'glm': '智谱GLM',
    };
    return names[model] || model;
}

function setupEventListeners() {
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');
    const selectFileBtn = document.getElementById('selectFileBtn');
    const refreshBtn = document.getElementById('refreshBtn');

    // File selection (prevent bubbling to dropZone to avoid double dialog)
    selectFileBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        if (isFileDialogOpen) return;
        isFileDialogOpen = true;
        fileInput.click();
        setTimeout(() => { isFileDialogOpen = false; }, 1000);
    });
    fileInput.addEventListener('change', (e) => {
        isFileDialogOpen = false;
        handleFileSelect(e);
    });

    // Drag and drop
    // Note: 移除点击 dropZone 弹框，避免与按钮交叉触发导致重复弹出

    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('drag-over');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('drag-over');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('drag-over');

        const files = e.dataTransfer.files;
        if (files.length > 0) {
            fileInput.files = files;
            handleFileSelect({ target: { files } });
        }
    });

    // Refresh history
    refreshBtn.addEventListener('click', loadHistory);
}

async function handleFileSelect(event) {
    const file = event.target.files[0];
    if (!file) return;

    // Show processing status
    showProcessingStatus('准备上传文件...');

    // Get settings
    const whisperModel = document.getElementById('whisperModel').value;
    const language = document.getElementById('language').value;
    const aiModel = document.getElementById('aiModel').value;
    const engine = document.getElementById('engine').value;
    const features = {
        summary: document.getElementById('featureSummary').checked,
        key_points: document.getElementById('featureKeyPoints').checked,
        action_items: document.getElementById('featureActionItems').checked,
        meeting_minutes: document.getElementById('featureMeetingMinutes').checked,
    };

    // Upload file
    const formData = new FormData();
    formData.append('file', file);
    formData.append('whisper_model', whisperModel);
    formData.append('language', language);
    formData.append('ai_model', aiModel);
    formData.append('features', JSON.stringify(features));
    formData.append('engine', engine);

    try {
        const response = await fetch(`${API_BASE}/transcribe`, {
            method: 'POST',
            body: formData,
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || '上传失败');
        }

        const data = await response.json();
        currentTranscriptionId = data.id;

        // Start polling for updates
        startPolling(data.id);

        // Refresh history
        await loadHistory();

    } catch (error) {
        console.error('Upload failed:', error);
        hideProcessingStatus();
        alert(`上传失败: ${error.message}`);
    }
}

function showProcessingStatus(message) {
    const statusEl = document.getElementById('processingStatus');
    const statusText = document.getElementById('statusText');
    const progressFill = document.getElementById('progressFill');

    statusText.textContent = message;
    progressFill.style.width = '0%';
    statusEl.style.display = 'flex';

    // Hide results
    document.getElementById('resultsSection').style.display = 'none';
}

function updateProcessingStatus(message, progress) {
    const statusText = document.getElementById('statusText');
    const progressFill = document.getElementById('progressFill');

    statusText.textContent = message;
    progressFill.style.width = `${progress}%`;
}

function hideProcessingStatus() {
    const statusEl = document.getElementById('processingStatus');
    statusEl.style.display = 'none';

    if (pollingInterval) {
        clearInterval(pollingInterval);
        pollingInterval = null;
    }
}

function startPolling(transcriptionId) {
    // Poll every 2 seconds
    pollingInterval = setInterval(async () => {
        try {
            const response = await fetch(`${API_BASE}/transcriptions/${transcriptionId}`);
            const data = await response.json();

            if (data.status === 'processing') {
                updateProcessingStatus('正在处理中...', 50);
            } else if (data.status === 'completed') {
                updateProcessingStatus('处理完成!', 100);
                setTimeout(() => {
                    hideProcessingStatus();
                    displayResults(data);
                    loadHistory();
                }, 1000);
            } else if (data.status === 'failed') {
                hideProcessingStatus();
                alert(`处理失败: ${data.error_message}`);
                loadHistory();
            }

        } catch (error) {
            console.error('Polling error:', error);
        }
    }, 2000);
}

function displayResults(data) {
    const resultsSection = document.getElementById('resultsSection');
    const resultsContent = document.getElementById('resultsContent');

    let html = `
        <div style="margin-bottom: 1rem;">
            <strong>文件名:</strong> ${data.filename}<br>
            <strong>处理时间:</strong> ${formatDate(data.created_at)}
        </div>
    `;

    if (data.summary) {
        html += `
            <h3>📝 摘要</h3>
            <p>${data.summary}</p>
        `;
    }

    if (data.key_points && data.key_points.length > 0) {
        html += `
            <h3>🔑 关键要点</h3>
            <ul>
                ${data.key_points.map(point => `<li>${point}</li>`).join('')}
            </ul>
        `;
    }

    if (data.action_items && data.action_items.length > 0) {
        html += `
            <h3>✅ 待办事项</h3>
            <ul>
                ${data.action_items.map(item => `
                    <li>${item.task}${item.assignee ? ` - 负责人: ${item.assignee}` : ''}</li>
                `).join('')}
            </ul>
        `;
    }

    if (data.meeting_minutes) {
        html += `
            <h3>📋 会议纪要</h3>
            <div style="white-space: pre-wrap;">${data.meeting_minutes}</div>
        `;
    }

    if (data.transcription) {
        html += `
            <h3>📄 完整转录</h3>
            <p>${data.transcription}</p>
        `;
    }

    html += `
        <div style="margin-top: 2rem;">
            <button class="btn btn-success" onclick="downloadResult(${data.id})">
                📥 下载完整报告 (Markdown)
            </button>
        </div>
    `;

    resultsContent.innerHTML = html;
    resultsSection.style.display = 'block';

    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

async function loadHistory() {
    const historyList = document.getElementById('historyList');
    historyList.innerHTML = '<p class="loading">加载中...</p>';

    try {
        const response = await fetch(`${API_BASE}/transcriptions`);
        const data = await response.json();

        if (data.length === 0) {
            historyList.innerHTML = '<p class="loading">暂无历史记录</p>';
            return;
        }

        historyList.innerHTML = data.map(item => `
            <div class="history-item" onclick="viewTranscription(${item.id})">
                <div class="history-item-header">
                    <span class="history-item-title">${item.filename}</span>
                    <span class="history-item-status status-${item.status}">
                        ${getStatusText(item.status)}
                    </span>
                </div>
                <div class="history-item-meta">
                    ${formatDate(item.created_at)}
                    ${item.duration ? ` • ${formatDuration(item.duration)}` : ''}
                </div>
                <div class="history-item-actions" onclick="event.stopPropagation()">
                    ${item.status === 'completed' ? `
                        <button class="btn btn-small btn-success" onclick="downloadResult(${item.id})">
                            下载
                        </button>
                    ` : ''}
                    <button class="btn btn-small btn-danger" onclick="deleteTranscription(${item.id})">
                        删除
                    </button>
                </div>
            </div>
        `).join('');

    } catch (error) {
        console.error('Failed to load history:', error);
        historyList.innerHTML = '<p class="loading">加载失败</p>';
    }
}

async function viewTranscription(id) {
    try {
        const response = await fetch(`${API_BASE}/transcriptions/${id}`);
        const data = await response.json();

        if (data.status === 'completed') {
            displayResults(data);
        } else if (data.status === 'processing') {
            currentTranscriptionId = id;
            showProcessingStatus('正在处理中...');
            startPolling(id);
        } else {
            alert(`状态: ${getStatusText(data.status)}`);
        }

    } catch (error) {
        console.error('Failed to view transcription:', error);
        alert('加载失败');
    }
}

async function deleteTranscription(id) {
    if (!confirm('确定要删除这条记录吗?')) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/transcriptions/${id}`, {
            method: 'DELETE',
        });

        if (response.ok) {
            await loadHistory();
            if (currentTranscriptionId === id) {
                document.getElementById('resultsSection').style.display = 'none';
            }
        } else {
            throw new Error('删除失败');
        }

    } catch (error) {
        console.error('Failed to delete:', error);
        alert('删除失败');
    }
}

function downloadResult(id) {
    window.open(`${API_BASE}/download/${id}`, '_blank');
}

// Helper functions
function getStatusText(status) {
    const statusMap = {
        'pending': '等待中',
        'processing': '处理中',
        'completed': '已完成',
        'failed': '失败',
    };
    return statusMap[status] || status;
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString('zh-CN');
}

function formatDuration(seconds) {
    const minutes = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${minutes}:${secs.toString().padStart(2, '0')}`;
}
