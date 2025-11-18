from modelo.conexionbd import ConexionBD
from modelo.producto import Producto

class ProductoDAO:
    def __init__(self):
        self.bd = ConexionBD()
        self.producto = Producto()
    
    def listarProductos(self):
        self.bd.establecerConexionBD()
        cursor = self.bd.conexion.cursor()
        sp = "exec [dbo].[sp_listar_productos]"
        cursor.execute(sp)
        filas =cursor.fetchall()
        
        self.bd.cerrarConexionBD()
        return filas

    def insertarProducto(self):
        self.bd.establecerConexionBD()
        sp = "exec [dbo].[sp_insertar_producto] @clave=?, @descripcion=?, @existencia=?, @precio=?"
        param =[self.producto.clave, self.producto.descripcion,self.producto.existencia,self.producto.precio]
        cursor = self.bd.conexion.cursor()
        cursor.execute(sp,param)
        cursor.commit()
        self.bd.cerrarConexionBD()
    
    def buscarProducto(self,clave:str):
        self.bd.establecerConexionBD()
        cursor = self.bd.conexion.cursor()
        sp = "exec [dbo].[sp_buscar_producto] @clave =?"
        param =[clave]
        cursor.execute(sp,param)
        filas =cursor.fetchall()
        
        self.bd.cerrarConexionBD()
        return filas
    
    def modificarProducto(self):
        self.bd.establecerConexionBD()
        sp = "exec [dbo].[sp_modificar_producto] @id_producto=?,@clave=?, @descripcion=?, @existencia=?, @precio=?"
        param =[self.producto.id_producto,self.producto.clave, self.producto.descripcion,self.producto.existencia,self.producto.precio]
        cursor = self.bd.conexion.cursor()
        cursor.execute(sp,param)
        cursor.commit()
        self.bd.cerrarConexionBD()
        
    def eliminarProducto(self,id_producto:int):
        self.bd.establecerConexionBD()
        sp = "exec [dbo].[sp_eliminar_producto] @id_producto=?"
        param =[id_producto]
        cursor = self.bd.conexion.cursor()
        cursor.execute(sp,param)
        cursor.commit()
        self.bd.cerrarConexionBD()