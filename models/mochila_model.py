import MySQLdb

class MochilaModel:
    def __init__(self):
        # Defina as credenciais do seu banco MySQL local aqui
        self.config = {
            'host': 'localhost',
            'user': 'root',       
            'passwd': '',        
            'db': 'knapsack_bd' 
        }

    def resolver_knapsack(self, capacidade_maxima, itens):
        """
        Algoritmo 0/1 Knapsack (Mochila) usando Programação Dinâmica.
        Recebe a capacidade máxima (peso) e a lista de itens.
        """
        n = len(itens)
        W = int(capacidade_maxima)
        
        # Cria a tabela de memorização (DP Table)
        K = [[0 for _ in range(W + 1)] for _ in range(n + 1)]

        for i in range(n + 1):
            for w in range(W + 1):
                if i == 0 or w == 0:
                    K[i][w] = 0
                # Se o peso do item atual é menor ou igual à capacidade parcial 'w'
                elif int(float(itens[i-1]['peso'])) <= w:
                    peso_item = int(float(itens[i-1]['peso']))
                    valor_item = int(float(itens[i-1]['valor']))
                    
                    K[i][w] = max(
                        valor_item + K[i-1][w - peso_item], 
                        K[i-1][w]
                    )
                else:
                    K[i][w] = K[i-1][w]

        # Reconstrói a solução para descobrir quais itens foram selecionados
        res = K[n][W]
        w = W
        itens_escolhidos = []
        
        for i in range(n, 0, -1):
            if res <= 0:
                break
            if res == K[i-1][w]:
                continue
            else:
                itens_escolhidos.append(itens[i-1])
                res -= int(float(itens[i-1]['valor']))
                w -= int(float(itens[i-1]['peso']))

        # Retorna o Valor Total Ótimo e a lista de dicionários dos itens que devem subir no caminhão
        return K[n][W], itens_escolhidos

    def salvar_no_banco(self, dados_transporte, itens_selecionados):
        """Grava os dados da tela e o resultado do algoritmo nas tabelas do MySQL"""
        db = MySQLdb.connect(**self.config)
        cursor = db.cursor()
        
        try:
            # 1. Insere o veículo/transporte
            sql_transporte = """
                INSERT INTO transportes 
                (motorista_nome, veiculo_placa, veiculo_tipo, tipo_carga_permitida, 
                 dimensao_comprimento, dimensao_largura, dimensao_altura, capacidade_maxima_kg) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(sql_transporte, (
                dados_transporte['motorista'], dados_transporte['placa'], dados_transporte['tipo'],
                dados_transporte['carga'], dados_transporte['comprimento'], dados_transporte['largura'],
                dados_transporte['altura'], dados_transporte['capacidade']
            ))
            transporte_id = cursor.lastrowid # Pega o ID gerado automaticamente

            # 2. Insere a viagem/carregamento vinculado ao transporte
            sql_carregamento = """
                INSERT INTO carregamentos 
                (transporte_id, destino, horario_saida, horario_chegada, observacoes) 
                VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(sql_carregamento, (
                transporte_id, dados_transporte['destino'], dados_transporte['saida'],
                dados_transporte['chegada'], dados_transporte['observacoes']
            ))
            carregamento_id = cursor.lastrowid

            # 3. Insere apenas os itens que o algoritmo selecionou
            sql_item = """
                INSERT INTO itens_estoque (carregamento_id, nome, peso_kg, valor_rs) 
                VALUES (%s, %s, %s, %s)
            """
            for item in itens_selecionados:
                # Como no HTML você tem quantidade, salvamos cada unidade individualmente se selecionada
                qtd = int(item.get('quantidade', 1))
                for _ in range(qtd):
                    cursor.execute(sql_item, (
                        carregamento_id, item['tipo'], item['peso'], item['valor']
                    ))
            
            db.commit()
            return True
        except Exception as e:
            db.rollback()
            print(f"Erro ao salvar no banco: {e}")
            return False
        finally:
            db.close()

    def obter_historico(self):
        db = MySQLdb.connect(**self.config)
        cursor = db.cursor()

        try:
            sql = """
                SELECT c.id AS carregamento_id,
                       t.motorista_nome,
                       t.veiculo_placa,
                       t.veiculo_tipo,
                       t.tipo_carga_permitida,
                       t.capacidade_maxima_kg,
                       c.destino,
                       c.horario_saida,
                       c.horario_chegada,
                       c.observacoes,
                       c.created_at AS data_criacao,
                       SUM(i.peso_kg) AS peso_total,
                       SUM(i.valor_rs) AS valor_total,
                       COUNT(i.id) AS total_itens,
                       GROUP_CONCAT(CONCAT(i.nome, ' (', i.peso_kg, 'kg, R$ ', i.valor_rs, ')') SEPARATOR ' | ') AS itens
                FROM transportes t
                JOIN carregamentos c ON c.transporte_id = t.id
                LEFT JOIN itens_estoque i ON i.carregamento_id = c.id
                GROUP BY c.id
                ORDER BY c.created_at DESC
            """
            cursor.execute(sql)
            rows = cursor.fetchall()

            historico = []
            for row in rows:
                historico.append({
                    'carregamento_id': row[0],
                    'motorista_nome': row[1],
                    'veiculo_placa': row[2],
                    'veiculo_tipo': row[3],
                    'tipo_carga_permitida': row[4],
                    'capacidade_maxima_kg': float(row[5] or 0),
                    'destino': row[6],
                    'horario_saida': str(row[7]),
                    'horario_chegada': str(row[8]),
                    'observacoes': row[9] or '',
                    'data_criacao': str(row[10]),
                    'peso_total': float(row[11] or 0),
                    'valor_total': float(row[12] or 0),
                    'total_itens': int(row[13] or 0),
                    'itens': row[14] or ''
                })

            return historico
        except Exception as e:
            print(f"Erro ao obter histórico do banco: {e}")
            return []
        finally:
            db.close()