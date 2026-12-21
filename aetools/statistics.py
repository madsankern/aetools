import requests
import polars as pl

from io import BytesIO

def get_dst_metadata(tablename=str):
    ''' get metadata for dst table '''

    url = 'https://api.statbank.dk/v1/tableinfo'

    response = requests.post(
        url,
        json={'table':tablename,'lang':'en'},
        timeout=30
        )

    response.raise_for_status()
    metadata = response.json()

    return metadata

def get_dst_data(tablename=str,select=dict):
    ''' get data from dst through api call '''

    url = "https://api.statbank.dk/v1/data"

    # a. api call
    response = requests.post(url,
                             json={
                                 "table": tablename,
                                 "format": "CSV",
                                 "variables": [{"code": k, "values": v} for k, v in select.items()],
                                 }
                            )

    # b. check for errors
    response.raise_for_status()

    # c. store raw data as a polars dataframe
    raw = pl.read_csv(
        BytesIO(response.content),
        separator=";",
        decimal_comma=True,
    )

    return raw