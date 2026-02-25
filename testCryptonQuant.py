from crypto_quant.data_pulling import fetch_fred_basis


if __name__ == "__main__":
    basis = fetch_fred_basis()
    print(basis.head())
    print(basis.tail())
    print(f"rows: {len(basis)}")
