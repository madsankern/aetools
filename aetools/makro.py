import polars as pl

# get polars combined dataframe from shock and base .gdx files
def get_df(model_shock:dict, 
           model_base:dict,
           var_of_interest:str,
           grouping_variable:str,
           group:str):
  
  # a. combine models in dict
  models = {
    'shock':model_shock,
    'base':model_base
  }

  # b. convert to polars dataframe
  df_grouped = {}
  for model in ['base','shock']:

    # i. get raw dataframe
    df_raw = pl.from_pandas(models[model][var_of_interest].reset_index())

    # ii. filter on grouping_variable
    df_grouped[model] = (
      df_raw
      .filter(pl.col(grouping_variable) == group)
      .drop(grouping_variable)
      .rename({var_of_interest:f'{var_of_interest}_{model}'})
      )

  # c. combine dataframes and compute
  df = (
    df_grouped['shock']
    
    # i. combine into one dataframe
    .join(df_grouped['base'],on='t',how='inner')

    # ii. calc pct difference
    .with_columns(
      (pl.col(f'{var_of_interest}_shock')/pl.col(f'{var_of_interest}_base')-1)
      .alias('diff'))
      .sort('t')
  )

  return df