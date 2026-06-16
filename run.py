from app import create_app

app = create_app()

print("\n===== DAFTAR ROUTE =====")
print(app.url_map)
print("========================\n")

if __name__ == '__main__':
    app.run(debug=True)