# -*- coding: utf-8 -*-
"""
Created on Mon Mar 25 05:46:22 2024

@author: Ika Candrawengi
"""

from datetime import timedelta
from airflow import DAG
from airflow.operators import PythonOperator
from airflow.utils.dates import days_ago

from simple_ETL import run_simple_etl


default_args = {
    'owner':'airflow',
    'depends_on_past': False,
    'start_date': days_ago(0,0,0,0,0),
    'email': ['airflow@example.com'],
    'email_on_failure':False,
    'email_on_retry':False,
    'retries':1,
    'retry_delay':timedelta(minutes=1)
}

dag = DAG(
    'simple_dag',
    default_args=default_args,
    description='First DAG with ETL Process!',
    schedule_interval=timedelta(days=1),
)

def just_a_function():
    print("I'm going to show you something :)")

run_etl = PythonOperator(
    task_id='whole_etl',
    python_callable=run_simple_etl,
    dag=dag,
)