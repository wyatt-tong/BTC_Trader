from OptimizeStrategy import run_optimization


if __name__ == "__main__":
    df = run_optimization()
    print(df.head(10))
