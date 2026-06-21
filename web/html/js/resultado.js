function formatCurrency(value) {
  return `R$ ${Number(value).toFixed(2).replace('.', ',')}`;
}

function formatWeight(value) {
  return `${Number(value).toFixed(2).replace('.', ',')} kg`;
}

function renderItemCard(item, rejected = false) {
  const nome = item.tipo || item.nome || 'Item sem nome';
  const peso = item.peso ? formatWeight(item.peso) : 'Peso não informado';
  const valor = item.valor ? formatCurrency(item.valor) : 'R$ 0,00';

  return `
    <div class="item-card${rejected ? ' rejected' : ''}">
      <span>${nome}</span>
      <span>${peso}</span>
      <span>${valor}</span>
    </div>
  `;
}

function exibirMensagemVazia() {
  document.getElementById('peso-utilizado').textContent = '0 / 0 kg';
  document.getElementById('volume-utilizado').textContent = '0 / 0 m³';
  document.getElementById('valor-total').textContent = 'R$ 0,00';
  document.getElementById('itens-selecionados').innerHTML = '<p class="empty">Nenhum resultado disponível.</p>';
  document.getElementById('itens-rejeitados').innerHTML = '';
}

function carregarResultado() {
  if (typeof eel === 'undefined') {
    exibirMensagemVazia();
    return;
  }

  eel.obter_resultado_temporario()(function(resultado) {
    if (!resultado || !resultado.itens_escolhidos) {
      exibirMensagemVazia();
      return;
    }

    document.getElementById('peso-utilizado').textContent = resultado.peso_utilizado || '0 / 0 kg';
    document.getElementById('volume-utilizado').textContent = resultado.volume_utilizado || '0 / 0 m³';
    document.getElementById('valor-total').textContent = formatCurrency(resultado.valor_total || 0);

    const selecionados = document.getElementById('itens-selecionados');
    const rejeitados = document.getElementById('itens-rejeitados');

    selecionados.innerHTML = resultado.itens_escolhidos.length
      ? resultado.itens_escolhidos.map(item => renderItemCard(item)).join('')
      : '<p class="empty">Nenhum item selecionado.</p>';

    rejeitados.innerHTML = resultado.itens_rejeitados && resultado.itens_rejeitados.length
      ? resultado.itens_rejeitados.map(item => renderItemCard(item, true)).join('')
      : '<p class="empty">Nenhum item rejeitado.</p>';
  });
}

window.addEventListener('DOMContentLoaded', carregarResultado);
