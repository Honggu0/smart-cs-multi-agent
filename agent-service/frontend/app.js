(() => {
  const API_BASE = window.location.protocol === 'file:' ? 'http://localhost:8000' : window.location.origin;

  const state = {
    sessionId: null,
    accessToken: '',
    userId: null,
    sending: false,
  };

  const $ = (selector) => document.querySelector(selector);
  const $$ = (selector) => [...document.querySelectorAll(selector)];

  const els = {
    healthDot: $('#healthDot'), healthText: $('#healthText'),
    messages: $('#messages'), welcome: $('#welcomeState'),
    form: $('#chatForm'), input: $('#messageInput'), send: $('#sendBtn'), charCount: $('#charCount'),
    sessionShort: $('#sessionShort'), sessionValue: $('#sessionValue'),
    intentValue: $('#intentValue'), complianceValue: $('#complianceValue'), latencyValue: $('#latencyValue'),
    runState: $('#runState'), trace: $('#trace'),
    toolsList: $('#toolsList'), toolCount: $('#toolCount'), toast: $('#toast'),
    historyDialog: $('#historyDialog'), historyContent: $('#historyContent'),
  };

  const defaultTrace = [
    { agent: 'supervisor', label: 'Supervisor', detail: '意图判断与编排' },
    { agent: 'agent', label: '待路由', detail: '等待用户请求' },
    { agent: 'compliance_check', label: 'Compliance', detail: '敏感内容与合规审查' },
    { agent: 'synthesize', label: 'Synthesize', detail: '汇总最终响应' },
  ];

  const descriptions = {
    supervisor: '意图判断与编排',
    knowledge_rag: '检索知识库并生成回答',
    ticket_handler: '创建、查询或处理客服工单',
    compliance_check: '敏感内容与合规审查',
    synthesize: '汇总最终响应',
  };

  function toast(message) {
    els.toast.textContent = message;
    els.toast.classList.add('show');
    clearTimeout(toast.timer);
    toast.timer = setTimeout(() => els.toast.classList.remove('show'), 2200);
  }

  function setHealth(ok) {
    els.healthDot.classList.toggle('online', ok);
    els.healthDot.classList.toggle('offline', !ok);
    els.healthText.textContent = ok ? '系统在线' : '连接失败';
  }

  function scrollMessagesToBottom(behavior = 'smooth') {
    requestAnimationFrame(() => {
      if (!els.messages) return;
      els.messages.scrollTo({ top: els.messages.scrollHeight, behavior });
    });
  }

  function autoResize() {
    els.input.style.height = 'auto';
    const viewportCap = Math.max(100, Math.min(170, window.innerHeight * 0.26));
    els.input.style.height = `${Math.min(els.input.scrollHeight, viewportCap)}px`;
    els.input.style.overflowY = els.input.scrollHeight > viewportCap ? 'auto' : 'hidden';
    els.charCount.textContent = els.input.value.length;
  }

  function setSession(id) {
    state.sessionId = id || null;
    const short = id ? `${id.slice(0, 8)}…${id.slice(-5)}` : '尚未创建';
    els.sessionShort.textContent = short;
    els.sessionValue.textContent = id ? short : '—';
  }

  function addMessage(role, text, meta = {}) {
    els.welcome.classList.add('hidden');
    const item = document.createElement('article');
    item.className = `message ${role}`;

    const label = document.createElement('div');
    label.className = 'message-label';
    label.textContent = role === 'user' ? 'YOU' : 'SYSTEM';

    const body = document.createElement('div');
    body.className = 'message-body';
    body.textContent = text;

    if (role === 'assistant' && (meta.intent || meta.latency)) {
      const metaEl = document.createElement('div');
      metaEl.className = 'message-meta';
      metaEl.textContent = [meta.intent, meta.latency ? `${meta.latency} ms` : null]
        .filter(Boolean)
        .join(' · ');
      body.appendChild(metaEl);
    }

    item.append(label, body);
    els.messages.appendChild(item);
    scrollMessagesToBottom();
    return item;
  }

  function addLoading() {
    els.welcome.classList.add('hidden');
    const item = document.createElement('article');
    item.className = 'message assistant loading-message';
    item.innerHTML = '<div class="message-label">SYSTEM</div><div class="message-body"><span class="loading-bars"><i></i><i></i><i></i></span><span>Agent 正在协同处理…</span></div>';
    els.messages.appendChild(item);
    scrollMessagesToBottom();
    return item;
  }

  let liveTraceSteps = [];

  function renderTrace(steps, mode = 'live') {
    const safeSteps = Array.isArray(steps) && steps.length ? steps : defaultTrace;
    els.trace.innerHTML = '';

    safeSteps.forEach((step, index) => {
      if (index > 0) {
        const line = document.createElement('div');
        line.className = 'trace-line';
        els.trace.appendChild(line);
      }

      const node = document.createElement('div');
      const status = step.status || (mode === 'idle' ? 'waiting' : 'completed');
      const isFailed = status === 'failed';
      const isRunning = status === 'running';
      const isDone = status === 'completed';
      node.className = `trace-node ${isFailed || isRunning ? 'active' : (isDone ? 'done' : '')}`;

      const number = String(index + 1).padStart(2, '0');
      const numericDuration = Number(step.duration_ms);
      const duration = Number.isFinite(numericDuration) && numericDuration > 0
        ? `${Math.round(numericDuration)} ms`
        : null;
      const detail = step.detail || descriptions[step.agent] || 'Agent 节点';
      const statusText = status.toUpperCase();
      const meta = [detail, duration, statusText].filter(Boolean).join(' · ');

      const indexEl = document.createElement('span');
      indexEl.className = 'trace-index';
      indexEl.textContent = number;

      const content = document.createElement('div');
      const title = document.createElement('strong');
      title.textContent = step.label || step.agent || 'Agent';
      const small = document.createElement('small');
      small.textContent = meta;
      content.append(title, small);

      node.append(indexEl, content);
      els.trace.appendChild(node);
    });
  }

  function resetTrace() {
    liveTraceSteps = [];
    els.runState.className = 'run-state';
    els.runState.textContent = 'IDLE';
    renderTrace(defaultTrace.map(step => ({ ...step, status: 'waiting' })), 'idle');
  }

  function startTrace() {
    liveTraceSteps = [{
      agent: 'supervisor',
      label: 'Supervisor',
      detail: descriptions.supervisor,
      status: 'running',
      duration_ms: 0,
    }];
    els.runState.className = 'run-state running';
    els.runState.textContent = 'RUNNING';
    renderTrace(liveTraceSteps);
  }

  function upsertTrace(step) {
    if (!step || !step.agent) return;

    const index = liveTraceSteps.findIndex(item => item.agent === step.agent);
    if (index >= 0) {
      liveTraceSteps[index] = { ...liveTraceSteps[index], ...step };
    } else {
      liveTraceSteps.push(step);
    }
    renderTrace(liveTraceSteps);
  }

  function finishTrace(traceSteps, compliancePassed) {
    if (Array.isArray(traceSteps) && traceSteps.length) {
      liveTraceSteps = traceSteps.map(step => ({ ...step, status: step.status || 'completed' }));
    }
    renderTrace(liveTraceSteps);
    els.runState.className = `run-state ${compliancePassed ? 'done' : 'error'}`;
    els.runState.textContent = compliancePassed ? 'DONE' : 'REVIEW';
  }

  function errorTrace() {
    els.runState.className = 'run-state error';
    els.runState.textContent = 'ERROR';
  }

  async function fetchJSON(path, options = {}) {
    const response = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers: { ...options.headers, ...(state.accessToken ? { Authorization: `Bearer ${state.accessToken}` } : {}) },
    });
    let payload = null;
    try { payload = await response.json(); } catch (_) {}
    if (!response.ok) throw new Error(payload?.detail || payload?.message || `HTTP ${response.status}`);
    return payload;
  }

  async function checkHealth() {
    try {
      await fetchJSON('/health');
      setHealth(true);
    } catch (_) {
      setHealth(false);
    }
  }

  async function loadTools() {
    if (!state.accessToken) {
      els.toolsList.innerHTML = '<div class="empty-line">认证后查看工具</div>';
      return;
    }
    try {
      const data = await fetchJSON('/api/tools');
      const tools = Array.isArray(data.tools) ? data.tools : [];
      els.toolCount.textContent = tools.length;
      els.toolsList.innerHTML = '';

      if (!tools.length) {
        els.toolsList.innerHTML = '<div class="empty-line">当前未发现 MCP 工具</div>';
        return;
      }

      tools.slice(0, 8).forEach(tool => {
        const item = document.createElement('div');
        item.className = 'tool-item';
        const name = tool.name || tool.title || 'Unnamed tool';
        const description = tool.description || tool.summary || '可通过 MCP 调用';
        item.innerHTML = '<strong></strong><span></span>';
        item.querySelector('strong').textContent = name;
        item.querySelector('span').textContent = description;
        els.toolsList.appendChild(item);
      });
    } catch (_) {
      els.toolsList.innerHTML = '<div class="empty-line">工具列表加载失败</div>';
    }
  }

  async function postSSE(path, body, onEvent) {
    const response = await fetch(`${API_BASE}${path}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'text/event-stream',
        'Authorization': `Bearer ${state.accessToken}`,
      },
      body: JSON.stringify(body),
    });

    if (!response.ok) {
      let detail = `HTTP ${response.status}`;
      try {
        const payload = await response.json();
        detail = payload?.detail || payload?.message || detail;
      } catch (_) {}
      throw new Error(detail);
    }

    if (!response.body) throw new Error('浏览器不支持流式响应');

    const reader = response.body.getReader();
    const decoder = new TextDecoder('utf-8');
    let buffer = '';

    const dispatchBlock = (block) => {
      if (!block.trim()) return;
      let eventName = 'message';
      const dataLines = [];

      block.split('\n').forEach(line => {
        if (line.startsWith('event:')) {
          eventName = line.slice(6).trim();
        } else if (line.startsWith('data:')) {
          dataLines.push(line.slice(5).trimStart());
        }
      });

      if (!dataLines.length) return;
      const raw = dataLines.join('\n');
      let payload = raw;
      try { payload = JSON.parse(raw); } catch (_) {}
      onEvent(eventName, payload);
    };

    while (true) {
      const { value, done } = await reader.read();
      buffer += decoder.decode(value || new Uint8Array(), { stream: !done });
      buffer = buffer.replace(/\r\n/g, '\n');

      let boundary = buffer.indexOf('\n\n');
      while (boundary >= 0) {
        const block = buffer.slice(0, boundary);
        buffer = buffer.slice(boundary + 2);
        dispatchBlock(block);
        boundary = buffer.indexOf('\n\n');
      }

      if (done) break;
    }

    if (buffer.trim()) dispatchBlock(buffer);
  }

  async function sendMessage(message) {
    const value = message.trim();
    if (!value || state.sending) return;
    if (!state.accessToken || !state.userId) {
      toast('请先填写访问凭据并验证身份');
      $('#accessToken').focus();
      return;
    }

    state.sending = true;
    els.send.disabled = true;
    addMessage('user', value);
    els.input.value = '';
    autoResize();
    startTrace();

    els.intentValue.textContent = 'routing…';
    els.complianceValue.textContent = 'checking…';
    els.latencyValue.textContent = '—';

    const loading = addLoading();
    const started = performance.now();
    let resultReceived = false;

    try {
      await postSSE('/api/chat/stream', {
        message: value,
        session_id: state.sessionId,
      }, (eventName, data) => {
        if (eventName === 'session') {
          setSession(data.session_id);
          return;
        }

        if (eventName === 'trace') {
          upsertTrace(data);
          if (data.status === 'running') {
            els.runState.className = 'run-state running';
            els.runState.textContent = 'RUNNING';
          }
          return;
        }

        if (eventName === 'state') {
          if (data.intent) els.intentValue.textContent = data.intent;
          if (typeof data.compliance_passed === 'boolean') {
            els.complianceValue.textContent = data.compliance_passed ? 'passed' : 'review';
          }
          return;
        }

        if (eventName === 'result') {
          resultReceived = true;
          loading.remove();
          setSession(data.session_id);

          const latency = Math.round(Number(data.total_duration_ms) || (performance.now() - started));
          els.intentValue.textContent = data.intent || 'unknown';
          els.complianceValue.textContent = data.compliance_passed ? 'passed' : 'review';
          els.latencyValue.textContent = `${latency} ms`;

          finishTrace(data.trace_steps || liveTraceSteps, data.compliance_passed);
          addMessage('assistant', data.response || '系统未返回内容。', {
            intent: data.intent,
            latency,
          });
          return;
        }

        if (eventName === 'error') {
          throw new Error(data?.message || '流式请求失败');
        }
      });

      if (!resultReceived) throw new Error('SSE连接结束，但没有收到最终结果');
    } catch (error) {
      if (loading.isConnected) loading.remove();
      errorTrace();
      els.intentValue.textContent = 'error';
      els.complianceValue.textContent = '—';
      addMessage('assistant', `请求失败：${error.message}`);
      toast('请求失败，请检查后端控制台');
    } finally {
      state.sending = false;
      els.send.disabled = false;
      els.input.focus();
    }
  }

  async function showHistory() {
    if (!state.sessionId) {
      toast('当前还没有会话记录');
      return;
    }

    els.historyContent.innerHTML = '<div class="empty-line">正在读取短期记忆…</div>';
    els.historyDialog.showModal();

    try {
      const data = await fetchJSON(`/api/history/${encodeURIComponent(state.sessionId)}`);
      const messages = Array.isArray(data.messages) ? data.messages : [];
      els.historyContent.innerHTML = '';

      if (!messages.length) {
        els.historyContent.innerHTML = '<div class="empty-line">该会话暂无历史记录</div>';
        return;
      }

      messages.forEach(message => {
        const row = document.createElement('div');
        row.className = 'history-row';

        const role = document.createElement('div');
        role.className = 'history-role';
        role.textContent = message.role || message.type || 'message';

        const text = document.createElement('div');
        text.className = 'history-text';
        text.textContent = message.content ?? message.message ?? JSON.stringify(message);

        row.append(role, text);
        els.historyContent.appendChild(row);
      });
    } catch (error) {
      els.historyContent.innerHTML = `<div class="empty-line">读取失败：${escapeHTML(error.message)}</div>`;
    }
  }

  function escapeHTML(value) {
    const div = document.createElement('div');
    div.textContent = value;
    return div.innerHTML;
  }

  function newSession() {
    setSession(null);
    els.messages.innerHTML = '';
    els.welcome.classList.remove('hidden');
    els.intentValue.textContent = '—';
    els.complianceValue.textContent = '—';
    els.latencyValue.textContent = '—';
    resetTrace();
    toast('已创建新的本地会话');
    els.input.focus();
  }

  function clearIdentity() {
    state.accessToken = '';
    state.userId = null;
    $('#accessToken').value = '';
    $('#identityStatus').textContent = '尚未认证';
    els.historyDialog.close();
    els.historyContent.textContent = '';
    newSession();
    loadTools();
  }

  $('#authenticateBtn').addEventListener('click', async () => {
    if (state.sending) return;
    const token = $('#accessToken').value.trim();
    clearIdentity();
    if (!token) return;
    state.accessToken = token;
    try {
      const me = await fetchJSON('/api/me');
      if (state.accessToken !== token) return;
      state.userId = me.user_id;
      $('#identityStatus').textContent = `已认证：${me.user_id}`;
      await loadTools();
    } catch (error) {
      if (state.accessToken !== token) return;
      clearIdentity();
      $('#identityStatus').textContent = error.message;
    }
  });
  $('#logoutBtn').addEventListener('click', () => {
    if (!state.sending) clearIdentity();
  });

  els.form.addEventListener('submit', event => {
    event.preventDefault();
    sendMessage(els.input.value);
  });

  els.input.addEventListener('input', autoResize);
  els.input.addEventListener('keydown', event => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      els.form.requestSubmit();
    }
  });

  $$('.prompt-chip').forEach(button => {
    button.addEventListener('click', () => {
      els.input.value = button.dataset.prompt || '';
      autoResize();
      els.form.requestSubmit();
    });
  });

  $('#newSessionBtn').addEventListener('click', newSession);
  $('#historyBtn').addEventListener('click', showHistory);
  $('#closeHistoryBtn').addEventListener('click', () => els.historyDialog.close());
  $('#refreshBtn').addEventListener('click', async () => {
    await Promise.all([checkHealth(), loadTools()]);
    toast('系统状态已刷新');
  });

  els.historyDialog.addEventListener('click', event => {
    if (event.target === els.historyDialog) els.historyDialog.close();
  });


  window.addEventListener('resize', () => {
    autoResize();
  }, { passive: true });

  autoResize();
  resetTrace();
  checkHealth();
  loadTools();
  setInterval(checkHealth, 30000);
})();
