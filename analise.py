import pandas as pd
import sqlite3

try:
    df_hotel = pd.read_excel('HotelCustomersDataset.xlsx')
    print("-> Arquivo carregado com sucesso!")
except FileNotFoundError:
    print("Erro: Arquivo não foi carregado!")
    exit()

#Corrigir age float/null...
media_age = df_hotel['Age'].mean()
df_hotel['Age'] = df_hotel['Age'].fillna(media_age).astype(int)

df_hotel = df_hotel.rename(columns = {
    'DaysSinceLastStay': 'Recency',
    'RoomNights': 'Frequency',
    'LodgingRevenue': 'Monetary'
})

#Cadastros sem nenhum check-in (Recency = -1) ficam fora do RFM
hospedou = df_hotel['BookingsCheckedIn'] > 0
df_rfm = df_hotel[hospedou].copy()

df_rfm['R_Score'] = pd.qcut(df_rfm['Recency'], 4, labels = [4, 3, 2, 1])
df_rfm['F_Score'] = pd.qcut(df_rfm['Frequency'].rank(method = 'first'), 4, labels = [1, 2, 3, 4])
df_rfm['M_Score'] = pd.qcut(df_rfm['Monetary'].rank(method = 'first'), 4, labels = [1, 2, 3, 4])
df_rfm['RFM_Score'] = df_rfm['R_Score'].astype(str) + df_rfm['F_Score'].astype(str) + df_rfm['M_Score'].astype(str)

segment_map = {
    r'[3-4][3-4][3-4]': 'Campeões',
    r'[2-4][1-3][1-3]': 'Clientes Fiéis',
    r'[3-4][1-2][1-4]': 'Potencialmente Fiéis',
    r'[3-4]44': 'Novos Clientes',
    r'1[1-4][1-4]': 'Em Risco',
    r'2[3-4][3-4]': 'Precisam de Atenção',
    r'[1-2][1-2][1-2]': 'Hibernando'
}

df_rfm['Segmento'] = df_rfm['RFM_Score'].replace(segment_map, regex=True)
df_rfm['Segmento'] = df_rfm['Segmento'].replace(to_replace=r'^\d+$', value='Outros', regex=True)

colunas_rfm = ['R_Score', 'F_Score', 'M_Score', 'RFM_Score', 'Segmento']
df_hotel = df_hotel.join(df_rfm[colunas_rfm])
df_hotel['Segmento'] = df_hotel['Segmento'].fillna('Sem Hospedagem')

print(df_hotel['Segmento'].value_counts())

#SQL
db_name = 'hotel.db'
conn = sqlite3.connect(db_name)
print(f"-> Conexão criada com o banco de dados '{db_name}' estabelecida com sucesso!")

df_hotel.to_sql('clientes', conn, if_exists = 'replace', index = False)
print("-> DataFrame salvo na tabela 'clientes' com sucesso.")
conn.close()
