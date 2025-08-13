// Socket.IO 연결
const socket = io();

// 전역 변수
let botRunning = false;
let currentPrice = 0;

// DOM 요소들
const elements = {
    currentPrice: document.getElementById('current-price'),
    statusIndicator: document.getElementById('status-indicator'),
    botStatus: document.getElementById('bot-status'),
    startBot: document.getElementById('start-bot'),
    stopBot: document.getElementById('stop-bot'),
    position: document.getElementById('position'),
    entryPrice: document.getElementById('entry-price'),
    quantityDisplay: document.getElementById('quantity-display'),
    currentPnl: document.getElementById('current-pnl'),
    currentPnlPercent: document.getElementById('current-pnl-percent'),
    entryTime: document.getElementById('entry-time'),
    totalPnl: document.getElementById('total-pnl'),
    winRate: document.getElementById('win-rate'),
    totalTrades: document.getElementById('total-trades'),
    winCount: document.getElementById('win-count'),
    lossCount: document.getElementById('loss-count'),
    signal: document.getElementById('signal'),
    rsi: document.getElementById('rsi'),
    smaShort: document.getElementById('sma-short'),
    smaLong: document.getElementById('sma-long'),
    signalStrength: document.getElementById('signal-strength'),
    tradesTable: document.getElementById('trades-table')
};

// 초기화
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupEventListeners();
    startDataRefresh();
});

function initializeApp() {
    // 초기 상태 로드
    loadBotStatus();
    loadCurrentPrice();
    loadIndicators();
    loadTrades();
}

function setupEventListeners() {
    // 봇 시작 버튼
    elements.startBot.addEventListener('click', function() {
        startBot();
    });

    // 봇 중지 버튼
    elements.stopBot.addEventListener('click', function() {
        stopBot();
    });

    // Socket.IO 이벤트
    socket.on('connected', function(data) {
        console.log('Socket.IO 연결됨:', data);
    });

    socket.on('bot_status', function(status) {
        updateBotStatus(status);
    });

    socket.on('price_update', function(data) {
        updateCurrentPrice(data.price);
    });
}

function startDataRefresh() {
    // 5초마다 데이터 새로고침
    setInterval(function() {
        if (!botRunning) {
            loadCurrentPrice();
            loadIndicators();
        }
    }, 5000);
}

// 봇 제어 함수들
async function startBot() {
    try {
        elements.startBot.disabled = true;
        elements.startBot.innerHTML = '<span class="spinner"></span> 시작 중...';

        const response = await fetch('/api/start', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });

        const data = await response.json();

        if (response.ok) {
            showAlert('봇이 시작되었습니다.', 'success');
            botRunning = true;
            updateStatusIndicator(true);
        } else {
            showAlert(data.error || '봇 시작에 실패했습니다.', 'danger');
        }
    } catch (error) {
        showAlert('봇 시작 중 오류가 발생했습니다.', 'danger');
        console.error('봇 시작 오류:', error);
    } finally {
        elements.startBot.disabled = false;
        elements.startBot.innerHTML = '<i class="fas fa-play"></i> 봇 시작';
    }
}

async function stopBot() {
    try {
        elements.stopBot.disabled = true;
        elements.stopBot.innerHTML = '<span class="spinner"></span> 중지 중...';

        const response = await fetch('/api/stop', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });

        const data = await response.json();

        if (response.ok) {
            showAlert('봇이 중지되었습니다.', 'success');
            botRunning = false;
            updateStatusIndicator(false);
        } else {
            showAlert(data.error || '봇 중지에 실패했습니다.', 'danger');
        }
    } catch (error) {
        showAlert('봇 중지 중 오류가 발생했습니다.', 'danger');
        console.error('봇 중지 오류:', error);
    } finally {
        elements.stopBot.disabled = false;
        elements.stopBot.innerHTML = '<i class="fas fa-stop"></i> 봇 중지';
    }
}

// 데이터 로드 함수들
async function loadBotStatus() {
    try {
        const response = await fetch('/api/status');
        const status = await response.json();

        if (response.ok && !status.error) {
            updateBotStatus(status);
        }
    } catch (error) {
        console.error('봇 상태 로드 오류:', error);
    }
}

async function loadCurrentPrice() {
    try {
        const response = await fetch('/api/price');
        const data = await response.json();

        if (response.ok && data.price) {
            updateCurrentPrice(data.price);
        }
    } catch (error) {
        console.error('가격 로드 오류:', error);
    }
}

async function loadIndicators() {
    try {
        const response = await fetch('/api/indicators');
        const data = await response.json();

        if (response.ok && !data.error) {
            updateIndicators(data);
        }
    } catch (error) {
        console.error('지표 로드 오류:', error);
    }
}

async function loadTrades() {
    try {
        const response = await fetch('/api/trades?limit=20');
        const trades = await response.json();

        if (response.ok) {
            updateTradesTable(trades);
        }
    } catch (error) {
        console.error('거래 내역 로드 오류:', error);
    }
}

// UI 업데이트 함수들
function updateBotStatus(status) {
    botRunning = status.is_running;
    
    // 상태 표시기 업데이트
    updateStatusIndicator(status.is_running);
    
    // 포지션 정보 업데이트
    elements.position.textContent = status.position || '없음';
    elements.entryPrice.textContent = status.entry_price ? `$${status.entry_price.toFixed(2)}` : '-';
    elements.quantityDisplay.textContent = status.quantity || '-';
    elements.entryTime.textContent = status.entry_time ? formatDateTime(status.entry_time) : '-';
    
    // 손익 정보 업데이트
    if (status.current_pnl !== undefined) {
        elements.currentPnl.textContent = `$${status.current_pnl.toFixed(2)}`;
        elements.currentPnl.className = status.current_pnl >= 0 ? 'positive' : 'negative';
    } else {
        elements.currentPnl.textContent = '-';
        elements.currentPnl.className = '';
    }
    
    if (status.current_pnl_percent !== undefined) {
        elements.currentPnlPercent.textContent = `${status.current_pnl_percent.toFixed(2)}%`;
        elements.currentPnlPercent.className = status.current_pnl_percent >= 0 ? 'positive' : 'negative';
    } else {
        elements.currentPnlPercent.textContent = '-';
        elements.currentPnlPercent.className = '';
    }
    
    // 통계 정보 업데이트
    elements.totalPnl.textContent = `$${status.total_pnl.toFixed(2)}`;
    elements.totalPnl.className = status.total_pnl >= 0 ? 'positive' : 'negative';
    
    elements.winRate.textContent = `${status.win_rate.toFixed(1)}%`;
    elements.totalTrades.textContent = status.total_trades;
    elements.winCount.textContent = status.win_count;
    elements.lossCount.textContent = status.loss_count;
}

function updateCurrentPrice(price) {
    currentPrice = price;
    elements.currentPrice.textContent = `$${price.toFixed(2)}`;
}

function updateIndicators(data) {
    elements.rsi.textContent = data.rsi ? data.rsi.toFixed(2) : '-';
    elements.smaShort.textContent = data.sma_short ? data.sma_short.toFixed(2) : '-';
    elements.smaLong.textContent = data.sma_long ? data.sma_long.toFixed(2) : '-';
    elements.signalStrength.textContent = data.signal_strength ? `${data.signal_strength.toFixed(1)}%` : '-';
    elements.signal.textContent = data.signal || '-';
    
    // RSI 색상 설정
    if (data.rsi) {
        if (data.rsi > 70) {
            elements.rsi.className = 'negative';
        } else if (data.rsi < 30) {
            elements.rsi.className = 'positive';
        } else {
            elements.rsi.className = 'neutral';
        }
    }
}

function updateTradesTable(trades) {
    if (trades.length === 0) {
        elements.tradesTable.innerHTML = '<tr><td colspan="6" class="text-center">거래 내역이 없습니다.</td></tr>';
        return;
    }
    
    const tbody = elements.tradesTable;
    tbody.innerHTML = '';
    
    trades.reverse().forEach(trade => {
        const row = document.createElement('tr');
        
        const time = formatDateTime(trade.time);
        const type = trade.type === 'BUY' ? '매수' : '매도';
        const price = `$${parseFloat(trade.price).toFixed(2)}`;
        const quantity = parseFloat(trade.quantity).toFixed(6);
        
        let pnl = '-';
        let pnlClass = '';
        if (trade.pnl !== undefined) {
            pnl = `$${trade.pnl.toFixed(2)}`;
            pnlClass = trade.pnl >= 0 ? 'positive' : 'negative';
        }
        
        const reason = trade.reason || '-';
        
        row.innerHTML = `
            <td>${time}</td>
            <td><span class="badge ${trade.type === 'BUY' ? 'bg-success' : 'bg-danger'}">${type}</span></td>
            <td>${price}</td>
            <td>${quantity}</td>
            <td class="${pnlClass}">${pnl}</td>
            <td>${reason}</td>
        `;
        
        tbody.appendChild(row);
    });
}

function updateStatusIndicator(running) {
    const indicator = elements.statusIndicator;
    const statusText = elements.botStatus;
    
    if (running) {
        indicator.className = 'fas fa-circle status-indicator running pulse';
        statusText.textContent = '실행 중';
        elements.startBot.disabled = true;
        elements.stopBot.disabled = false;
    } else {
        indicator.className = 'fas fa-circle status-indicator stopped';
        statusText.textContent = '중지됨';
        elements.startBot.disabled = false;
        elements.stopBot.disabled = true;
    }
}

// 유틸리티 함수들
function formatDateTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString('ko-KR', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
    });
}

function showAlert(message, type) {
    // 기존 알림 제거
    const existingAlert = document.querySelector('.alert');
    if (existingAlert) {
        existingAlert.remove();
    }
    
    // 새 알림 생성
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // 페이지 상단에 추가
    const container = document.querySelector('.container-fluid');
    container.insertBefore(alertDiv, container.firstChild);
    
    // 5초 후 자동 제거
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}

// 숫자 포맷팅
function formatNumber(num, decimals = 2) {
    if (num === null || num === undefined) return '-';
    return parseFloat(num).toFixed(decimals);
}

// 색상 클래스 설정
function setColorClass(element, value, positiveClass = 'positive', negativeClass = 'negative', neutralClass = 'neutral') {
    element.className = '';
    if (value > 0) {
        element.classList.add(positiveClass);
    } else if (value < 0) {
        element.classList.add(negativeClass);
    } else {
        element.classList.add(neutralClass);
    }
}