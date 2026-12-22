import polars as pl
import matplotlib.pyplot as plt

# get polars combined dataframe from shock and base .gdx files
def get_diff(model_shock: dict,
           model_base: dict,
           var_of_interest: str,
           grouping_variable: str,
           group: str):

    # a. combine models in dict
    models = {
        'shock': model_shock,
        'base': model_base
    }

    # b. convert to polars dataframe
    df_grouped = {}
    for model in ['base', 'shock']:

        # i. get raw dataframe
        df_raw = pl.from_pandas(
            models[model][var_of_interest].reset_index()
        )

        # ii. filter on grouping_variable
        df_grouped[model] = (
            df_raw
            .filter(pl.col(grouping_variable) == group)
            .drop(grouping_variable)
            .rename({var_of_interest: f'{var_of_interest}_{model}'})
        )

    # c. get baseline GDP
    df_bnp = (
        pl.from_pandas(model_base['qBNP'].reset_index())
        .rename({'qBNP': 'qBNP_base'})
    )

    # d. combine dataframes and compute differences
    df = (
        df_grouped['shock']
        .join(df_grouped['base'], on='t', how='inner')
        .join(df_bnp, on='t', how='inner')
        .with_columns(
            (
                pl.col(f'{var_of_interest}_shock')
                / pl.col(f'{var_of_interest}_base') - 1
            ).alias(f'{var_of_interest}_diff_rel'),

            (
                (pl.col(f'{var_of_interest}_shock')
                 - pl.col(f'{var_of_interest}_base'))
                / pl.col('qBNP_base')
            ).alias(f'{var_of_interest}_diff_bnp')
        )
        .drop('qBNP_base')
        .sort('t')
    )

    return df

def decomp_gdp(model_shock,model_base,do_plot=True):

  # components:  Y = C + I + G + (X-M)

  # a. calc pct. deviation from base
  res = {}
  res['C'] = get_diff(model_shock,model_base,'qC','c_','cTot')
  res['I'] = get_diff(model_shock,model_base,'qI','i_','iTot')
  res['G'] = get_diff(model_shock,model_base,'qG','g_','gTot')
  res['X'] = get_diff(model_shock,model_base,'qX','x_','xTot')
  res['M'] = (
    get_diff(model_shock,model_base,'qM','s_','tot')
    .with_columns(-pl.col('qM_diff_bnp'))
    )

  # b. combine into dataframe
  df = res['C'].drop('qC_shock','qC_base') # use as master

  for component in ['I','G','X','M']:

    # i. rename difference for no merge conflicts
    to_join = (
      res[component]
      .drop(f'q{component}_shock',f'q{component}_base')
      )

    # ii. join dataframes
    df = df.join(to_join,on='t',how='inner')

  # c. plot results
  if do_plot:
    
    for component in ['C','I','G','X','M']:
      plt.plot(df['t'],df[f'q{component}_diff_bnp'],label=component)
    
    plt.hlines(y=0, xmin=df['t'].min(), xmax=df['t'].max(), ls='--', colors='k')
    plt.legend()

  return df