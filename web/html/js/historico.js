function formatCurrency(value) {
  return `R$ ${Number(value).toFixed(2).replace('.', ',')}`;
}

function formatDate(value) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }
  return date.toLocaleDateString('pt-BR', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric'
  });
}

function criarCardTransporte(transporte) {
  const status = transporte.total_itens > 0 ? 'entregue' : 'pendente';
  const statusLabel = transporte.total_itens > 0 ? 'Entregue' : 'Pendente';

  return `
    <div class="transport-card">
      <div class="transport-icon">
        <i class="ti ti-truck"></i>
      </div>

      <div class="transport-info">
        <h3>Transporte #${transporte.carregamento_id}</h3>
        <span>Motorista: ${transporte.motorista_nome}</span>
        <span>Placa: ${transporte.veiculo_placa}</span>
      </div>

      <div class="transport-detail">
        <i class="ti ti-map-pin"></i>
        <div>
          <small>Destino</small>
          <strong>${transporte.destino}</strong>
        </div>
      </div>

      <div class="transport-detail">
        <i class="ti ti-calendar"></i>
        <div>
          <small>Data</small>
          <strong>${formatDate(transporte.data_criacao)}</strong>
        </div>
      </div>

      <div class="transport-detail">
        <i class="ti ti-currency-real"></i>
        <div>
          <small>Valor</small>
          <strong>${formatCurrency(transporte.valor_total)}</strong>
        </div>
      </div>

      <div class="transport-actions">
        <span class="status ${status}">${statusLabel}</span>
        <button class="btn-secondary" onclick="mostrarDetalhes(${transporte.carregamento_id})">
          Ver detalhes
        </button>
      </div>
    </div>
  `;
}

function mostrarDetalhes(id) {
  alert(`Detalhes do transporte #${id}.`);
}

function carregarHistorico() {
  const container = document.getElementById('transport-list');

  if (typeof eel === 'undefined') {
    container.innerHTML = '';
    return;
  }

  eel.obter_historico()(function(historico) {

    if (!historico || historico.length === 0) {
      container.innerHTML = '<p class="empty">Nenhum transporte encontrado.</p>';
      return;
    }

    container.innerHTML = historico.map(criarCardTransporte).join('');
  });
}

window.addEventListener('DOMContentLoaded', carregarHistorico);
