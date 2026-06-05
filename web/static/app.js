document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('solver-form');
    const runBtn = document.getElementById('btn-run');
    const systemStatus = document.getElementById('system-status');
    const consoleStream = document.getElementById('console-stream');
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabPanels = document.querySelectorAll('.tab-panel');

    // State Mapping to Nodes
    const agentNodes = {
        'Planner Module': document.getElementById('node-planner'),
        'Explorer Module': document.getElementById('node-explorer'),
        'Coder Module': document.getElementById('node-coder'),
        'Tester Module': document.getElementById('node-tester'),
        'Reviewer Module': document.getElementById('node-reviewer'),
        'PR Gen Module': document.getElementById('node-pr')
    };

    // Tab Navigation
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            tabBtns.forEach(b => b.classList.remove('active'));
            tabPanels.forEach(p => p.classList.remove('active'));
            
            btn.classList.add('active');
            const targetId = btn.getAttribute('data-tab');
            document.getElementById(targetId).classList.add('active');
        });
    });

    // Form Submission
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const payload = {
            repo_path: document.getElementById('repo_path').value,
            issue_title: document.getElementById('issue_title').value,
            issue_desc: document.getElementById('issue_desc').value,
            provider: document.getElementById('provider').value,
            model: document.getElementById('model').value || null,
            api_key: document.getElementById('api_key').value || null
        };

        // Reset UI State
        runBtn.disabled = true;
        runBtn.textContent = "Workflow Running...";
        systemStatus.textContent = "Solver Running";
        systemStatus.className = "status-badge running";
        
        consoleStream.innerHTML = '<div class="console-line system-line">[System] Initiating workflow orchestration pipeline...</div>';
        
        // Reset all nodes to inactive
        Object.values(agentNodes).forEach(node => {
            node.className = 'agent-node';
        });

        // Trigger POST Request to API
        try {
            const response = await fetch('/api/run', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await response.json();
            appendLog('System', 'info', `Workflow started successfully. Hooking telemetry channel...`);
            
            // Connect to Event Stream (SSE)
            connectTelemetry();
        } catch (error) {
            appendLog('System', 'error', `Failed to initialize solver: ${error.message}`);
            runBtn.disabled = false;
            runBtn.textContent = "Launch Issue Solver Workflow";
            systemStatus.textContent = "Failed";
            systemStatus.className = "status-badge failed";
        }
    });

    // Connect Server-Sent Events
    let eventSource = null;
    function connectTelemetry() {
        if (eventSource) {
            eventSource.close();
        }
        
        eventSource = new EventSource('/api/events');
        
        eventSource.onmessage = (event) => {
            const data = JSON.parse(event.data);
            if (data.type === 'heartbeat') return;
            
            // Update node highlights on state updates
            if (data.agent && agentNodes[data.agent]) {
                const node = agentNodes[data.agent];
                
                // Set active node
                Object.values(agentNodes).forEach(n => n.classList.remove('active'));
                node.classList.add('active');
                
                if (data.type === 'complete') {
                    node.classList.add('completed');
                }
            }
            
            // Handle logging format
            let displayType = 'system';
            if (data.type === 'error') displayType = 'error';
            else if (data.type === 'complete') displayType = 'success';
            else if (data.type === 'tool_execution' || data.type === 'tool_response') displayType = 'info';
            else if (data.agent && data.agent !== 'System') displayType = 'agent';
            
            appendLog(data.agent, displayType, data.message);
            
            // Periodically refresh full state data
            refreshStateData();
        };

        eventSource.onerror = () => {
            eventSource.close();
        };
    }

    async function refreshStateData() {
        try {
            const res = await fetch('/api/status');
            const state = await res.json();
            
            if (state.status === 'completed' || state.status === 'failed') {
                runBtn.disabled = false;
                runBtn.textContent = "Launch Issue Solver Workflow";
                systemStatus.textContent = state.status.toUpperCase();
                systemStatus.className = `status-badge ${state.status}`;
                if (eventSource) eventSource.close();
            }

            // Fill Tab Content with Markdown Render
            if (state.planner_output) {
                renderMarkdown('tab-planner', state.planner_output);
            }
            if (state.explorer_output) {
                renderMarkdown('tab-explorer', state.explorer_output);
            }
            if (state.coder_output) {
                renderMarkdown('tab-coder', state.coder_output);
            }
            if (state.tester_output) {
                renderMarkdown('tab-tester', state.tester_output);
            }
            if (state.pr_output) {
                renderMarkdown('tab-pr', state.pr_output);
            }
        } catch (err) {
            console.error("Error refreshing state data:", err);
        }
    }

    function appendLog(agent, type, message) {
        const line = document.createElement('div');
        line.className = `console-line ${type}-line`;
        
        const timestamp = new Date().toLocaleTimeString();
        line.innerHTML = `[${timestamp}] <strong>[${agent}]</strong>: ${escapeHTML(message)}`;
        
        consoleStream.appendChild(line);
        consoleStream.scrollTop = consoleStream.scrollHeight;
    }

    function escapeHTML(str) {
        return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    }

    function renderMarkdown(elementId, markdownText) {
        const element = document.getElementById(elementId);
        if (!markdownText) return;
        
        let html = markdownText;
        
        // 1. Render Code blocks first (to prevent inline code parser from breaking backticks)
        const codeBlockRegex = /```(go|diff|markdown)?([\s\S]*?)```/gm;
        html = html.replace(codeBlockRegex, (match, lang, code) => {
            if (lang === 'diff') {
                const diffLines = code.trim().split('\n').map(line => {
                    if (line.startsWith('+')) return `<span class="diff-added">${escapeHTML(line)}</span>`;
                    if (line.startsWith('-')) return `<span class="diff-removed">${escapeHTML(line)}</span>`;
                    if (line.startsWith('@')) return `<span class="diff-comment">${escapeHTML(line)}</span>`;
                    return escapeHTML(line);
                }).join('\n');
                return `<pre class="code-diff">${diffLines}</pre>`;
            }
            return `<pre><code>${escapeHTML(code.trim())}</code></pre>`;
        });

        // 2. Render headers, inline styles, and lists
        html = html
            .replace(/^# (.*$)/gim, '<h1>$1</h1>')
            .replace(/^## (.*$)/gim, '<h2>$1</h2>')
            .replace(/^### (.*$)/gim, '<h3>$1</h3>')
            .replace(/\*\*(.*?)\*\*/gim, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/gim, '<em>$1</em>')
            .replace(/`([^`]+)`/gim, '<code>$1</code>')
            .replace(/^\- (.*$)/gim, '<li>$1</li>');
            
        // Wrap lists
        html = html.replace(/(<li>.*<\/li>)/gim, '<ul>$1</ul>');
        
        element.innerHTML = html;
    }
});
