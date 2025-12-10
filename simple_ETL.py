#!/usr/bin/env python
# coding: utf-8

# **Praktikum Data Integration dan ETL Data**
# 
# Pada praktikum ini yang akan dilakukan adalah mengintegrasikan data dari 3 source berbeda menjadi 1 kedalam satu database yang akan digunakan (dalam hal ini mySQL (contoh))
# 
# Adapun sumber data yang akan digunakan pada praktikum ini :
# 1. Data enumerasi (CSV File)
# 2. Data dimensi pegawai (Database mySQL)
# 3. Data dimensi Jabatan (XML File)

# **1. Importing Data dari CSV File**
# 

# In[1]:


import pandas as pd
import xml.etree.ElementTree as et
from pymysql import connect
from datetime import datetime
import datetime
from sqlalchemy import create_engine
import pymysql

# In[2]:

def run_simple_etl():
    data_1 = pd.read_csv("C:\\Users\Ika Candrawengi\Data\dim_remunerasi.csv",sep=";")
    data_1.head(5)
    
    
    # In[3]  
    # **3. Data XML File**
    
    # In[4]:
    
    def intr_docs(xml_doc, kolom):
        attr = xml_doc.attrib
    
    
        for xml in xml_doc.iter(kolom):
            doc_dict = attr.copy()
            doc_dict.update(xml.attrib)
            doc_dict[kolom] = xml.text
    
            yield doc_dict
    
    etree = et.parse("C:\\Users\Ika Candrawengi\Data\dim_jabatan.xml")
    doc_dict1 = pd.DataFrame(list(intr_docs(etree.getroot(), kolom='id')))
    doc_dict2 = pd.DataFrame(list(intr_docs(etree.getroot(), kolom='kode_jabatan')))
    doc_dict3 = pd.DataFrame(list(intr_docs(etree.getroot(), kolom='nama_jabatan')))
    data_2 = pd.concat([doc_dict1,doc_dict2, doc_dict3], axis=1)
    
    
    # **3. Data dari database mySQL**
    
    # In[9]:
    
    
    #import mysql.connector
    
    # Create a connection to the MySQL server
    conn = connect(user='root', passwd='ika010998', host='localhost')
    
    # Create a cursor to interact with the MySQL server
    cursor = conn.cursor()
    
    
    # In[10]:
    
    query = 'show databases'
    cursor.execute(query)
    databases = cursor.fetchall()
    
    # In[11]:
    
    
    # Create a connection to the MySQL server
    conn = connect(user='root', password='ika010998', host='localhost',database="dim_pegawai")
    
    # Create a cursor to interact with the MySQL server
    cursor = conn.cursor()
    
    
    # In[12]:
    
    
    query = 'show tables'
    cursor.execute(query)
    databases = cursor.fetchall()
    
    # In[13]:
    
    
    #select all data from dim_pegawai tables
    query = 'select * from dim_pegawai'
    cursor.execute(query)
    
    
    # In[14]:
    
    
    data_3 = pd.read_sql(query, conn)
    
    
    # In[15]:
    
    
    
    # In[16]:
    
    
    # In[17]:
    
    # # Merge All Data
    
    # In[18]:
    
    #copy semua data
    dim_pegawai = data_3.copy()
    dim_renumerasi = data_1.copy()
    dim_jabatan = data_2.copy()
    
    
    # In[19]:
    
    
    merge1 = dim_pegawai.merge(dim_renumerasi,left_on ='id', right_on='id_pegawai',how='inner',suffixes=('','_a'))
    
    
    # In[20]:
    
    
    ##drop kolom yang double
    to_drop=['id_pegawai','kode_jabatan_a','valid_from','valid_to']
    
    
    # In[21]:
    
    
    merge1 = merge1.drop(columns=to_drop)
    
    
    # In[22]:
    
    
    # In[23]:
    
    
    #rename kolom
    merge1 = merge1.rename({'id':'id_pegawai','id_a':'id'},axis=1)
    merge1.head()
    
    
    # In[24]:
    
    
    #merge 2 dimensi jabatan dan kode jabatan 
    merge2 = merge1.merge(dim_jabatan,on='kode_jabatan',how='inner')
    
    
    # In[25]:
    
    
    merge2 = merge2.rename({'id_x':'id_remunerasi','id_y':'id_jabatan'},axis=1)

    
    
    # In[26]:
    
    
    final_data = merge2.copy()
    to_drop = ['id_remunerasi','jenis','id_jabatan']
    final_data1 = final_data.drop(columns = to_drop)
    
    
    # In[27]:
    
    
    cal_total = final_data1.groupby(['id_pegawai']).sum().reset_index()

    
    
    # In[28]:
    
    
    final_data = cal_total[['id_pegawai','jumlah']]
    
    
    # In[29]:
    
    

    
    # In[31]:
    
    
    final_df = final_data.merge(final_data1,on='id_pegawai',how='left')
    
    
    # In[32]:
    
    
    final_df = final_df.drop(columns='jumlah_x')
    final_df = final_df.rename({'jumlah_y':'total_remunerasi'}, axis=1)

    
    
    # In[33]:
    
    

    
    
    # In[34]:
    
    final_df['tgl_lahir'] = pd.to_datetime(final_df['tgl_lahir'])
    final_df['tgl_lahir_ibu'] = pd.to_datetime(final_df['tgl_lahir_ibu'])
    
    
    # In[35]:
    
    

    
    
    # In[36]:
    
    
    # In[37]:
    
    
    #menghitung umur
    today = datetime.today()
    
    final_df['umur'] = final_df['tgl_lahir'].apply(
                   lambda x: today.year - x.year - 
                   ((today.month, today.day) < (x.month, x.day)) 
                   )
    
    
    # In[38]:
    
    
    final_df['umur_ibu'] = final_df['tgl_lahir_ibu'].apply(
                   lambda x: today.year - x.year - 
                   ((today.month, today.day) < (x.month, x.day)) 
                   )
    
    
    # In[39]:
    
    

    
    
    # In[40]:
    
    
    final_df = final_df.reindex(columns=['id_pegawai', 'nama_lengkap', 'tgl_lahir', 'umur', 'jenis_kelamin', 'kode_kelurahan', 
                                        'nama_kelurahan', 'kode_kecamatan', 'nama_kecamatan', 'kode_jabatan', 'nama_jabatan', 
                                         'nama_ibu', 'tgl_lahir_ibu', 'umur_ibu', 'total_remunerasi'])
   
    
    
    # In[41]:
    

    
    
    # In[43]:
    
    # In[50]:
    
    
    engine = create_engine("mysql+pymysql://root:ika010998@localhost:3306/dim_pegawai")
    
    
    # In[51]:
    try:
        final_df.to_sql("db_warehouse", engine, if_exists="append", index=False)
    except:
        print("Data already exist!")
    
    conn.close()
    print("Close database successfully")
