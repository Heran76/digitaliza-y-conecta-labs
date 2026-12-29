"""Laboratorio didáctico: dos compradores, una unidad disponible."""
import argparse
import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import psycopg
import mysql.connector

DB = dict(user=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"])


def conectar(motor):
    if motor == "postgres":
        return psycopg.connect(host="postgres", dbname=os.environ["DB_NAME"],
                               connect_timeout=10, **DB)
    return mysql.connector.connect(host="mysql", database=os.environ["DB_NAME"],
                                   connection_timeout=10, **DB)


def reiniciar(motor):
    # Exclusivamente sobre el esquema aislado del laboratorio.
    con = conectar(motor)
    try:
        cur = con.cursor()
        cur.execute("DROP TABLE IF EXISTS pedidos")
        cur.execute("DROP TABLE IF EXISTS productos")
        sufijo = " ENGINE=InnoDB" if motor == "mysql" else ""
        cur.execute("CREATE TABLE productos (id INT PRIMARY KEY, stock INT NOT NULL)" + sufijo)
        cur.execute("CREATE TABLE pedidos (id INT PRIMARY KEY, producto_id INT NOT NULL, "
                    "FOREIGN KEY (producto_id) REFERENCES productos(id))" + sufijo)
        cur.execute("INSERT INTO productos VALUES (1, 1)")
        con.commit()
    finally:
        con.close()


def comprar(motor, comprador, seguro, barrera):
    con = conectar(motor)
    try:
        cur = con.cursor()
        if motor == "mysql":
            cur.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
            con.start_transaction()
        else:
            cur.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")

        cur.execute("SELECT stock FROM productos WHERE id = 1")
        stock = cur.fetchone()[0]
        print(f"  Comprador {comprador}: observa stock = {stock}")
        # Los dos leen el mismo stock antes de intentar modificarlo.
        barrera.wait(timeout=30)
        if seguro:
            cur.execute("UPDATE productos SET stock = stock - 1 "
                        "WHERE id = 1 AND stock > 0")
            aceptado = cur.rowcount == 1
        else:
            aceptado = stock > 0
            if aceptado:
                cur.execute("UPDATE productos SET stock = stock - 1 WHERE id = 1")
        if aceptado:
            cur.execute("INSERT INTO pedidos (id, producto_id) VALUES (%s, 1)", (comprador,))
            con.commit()
            print(f"  Comprador {comprador}: pedido confirmado")
        else:
            con.rollback()
            print(f"  Comprador {comprador}: sin existencias")
        return aceptado
    except Exception:
        con.rollback()
        barrera.abort()
        raise
    finally:
        con.close()


def resultado(motor):
    con = conectar(motor)
    try:
        cur = con.cursor()
        cur.execute("SELECT stock FROM productos WHERE id = 1")
        stock = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM pedidos")
        return stock, cur.fetchone()[0]
    finally:
        con.close()


def caso(motor, seguro):
    reiniciar(motor)
    print(f"\n{motor.upper()} | {'CORREGIDO' if seguro else 'VULNERABLE'}")
    barrera = Barrier(2)
    with ThreadPoolExecutor(max_workers=2) as pool:
        futuros = [pool.submit(comprar, motor, i, seguro, barrera) for i in (1, 2)]
        confirmados = sum(f.result() for f in futuros)
    stock, pedidos = resultado(motor)
    print(f"  RESULTADO: stock={stock}, pedidos={pedidos}, confirmados={confirmados}")
    esperado = (0, 1, 1) if seguro else (-1, 2, 2)
    if (stock, pedidos, confirmados) != esperado:
        raise AssertionError(f"Se esperaba {esperado}; obtenido {(stock, pedidos, confirmados)}")
    print("  PRUEBA SUPERADA")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--motor", choices=("postgres", "mysql", "ambos"), default="ambos")
    args = parser.parse_args()
    for motor in ("postgres", "mysql") if args.motor == "ambos" else (args.motor,):
        caso(motor, False)
        caso(motor, True)
    print("\nTodas las comprobaciones solicitadas han pasado.")


if __name__ == "__main__":
    main()
