import reflex as rx
import asyncio
from util.notify import notify_component 
from modelo.producto import Producto
from modelo.productodao import ProductoDAO

class CrudState(rx.State):
    productos: list[Producto] = []  
    data: dict
    estatus: str = ""
    # Campos del producto que se va a editar
    id_producto_edit: int = 0
    clave_edit: str = ""
    descripcion_edit: str = ""
    existencia_edit: str = ""
    precio_edit: str = ""
    
    async def handleNotify(self):
        print("Dentro de manejador...")
        async with self:
            await asyncio.sleep(3)
            self.estatus=""
            print("Tiempo de mensaje transcurrido")

    @rx.event()
    async def get_all_productos(self): 
        productodao = ProductoDAO()
        lista = productodao.listarProductos()
        productos = []
        for prod in lista:
            productos.append(Producto(id_producto=prod[0],clave=prod[1],
                                      descripcion=prod[2],
                                      existencia=prod[3],precio=prod[4]))
        async with self:
            self.productos = productos

    

    @rx.event(background=True)
    async def crear_producto(self, data:dict):
        
        print('Agregado producto a la BD...')
        print("Datos recibidos:",data)
        productodao = ProductoDAO()
        productodao.producto.clave = data['clave']
        productodao.producto.descripcion = data['descripcion']
        productodao.producto.precio = data['precio']
        productodao.producto.existencia = data['existencia']
        productodao.insertarProducto()
        # 2) Refrescas la lista de productos en el estado
        await self.get_all_productos()
        
        async with self:
            self.estatus = "Producto registrado"
      
        await self.handleNotify()


    @rx.event(background=True)
    async def get_producto(self,clave:str): 
        productodao = ProductoDAO()
        lista = productodao.buscarProducto(clave)
        print(lista)
                
        async with self:   
            self.id_producto_edit = lista[0][0]
            self.clave_edit = lista[0][1]
            self.descripcion_edit = lista[0][2]
            self.precio_edit = lista[0][3]
            self.existencia_edit = lista[0][4]
            self.estatus = "Producto encontrado"
            print(self.clave_edit)
        
        
        
    @rx.event(background=True)
    async def modificar_producto(self, data:dict):
            print('Modificando producto a la BD...')
            print('Datos recibidos:',data)

            productodao = ProductoDAO()
            productodao.producto.id_producto = self.id_producto_edit
            productodao.producto.clave = data['clave_edit']
            productodao.producto.descripcion = data['descripcion_edit']
            productodao.producto.precio = data['precio_edit']
            productodao.producto.existencia = data['existencia_edit']
            productodao.modificarProducto()
            # 2) Refrescas la lista de productos en el estado
            await self.get_all_productos()
            
            async with self:
                self.estatus = "Producto modificado"
      
            await self.handleNotify()

    @rx.event(background=True)
    async def eliminar_producto(self,id_producto:int):
            print('Eliminando producto a la BD...')
            print('ID del producto a eliminar:',id_producto)
            productodao = ProductoDAO()
            productodao.eliminarProducto(id_producto)
            # 2) Refrescas la lista de productos en el estado
            await self.get_all_productos()
            
            async with self:
                self.estatus = "Producto eliminado"
      
            await self.handleNotify()

def index() -> rx.Component:
    # Welcome Page (Index)
    return rx.center(
        rx.button(
            "Ir a Catálogo de productos",
            on_click=ir_a_otra_pagina
        )
    )

def ir_a_otra_pagina():
    return rx.redirect("/crud")


@rx.page(route='/crud',title='CRUD',on_load=CrudState.get_all_productos)
def crud() -> rx.Component:
    return rx.flex(
        rx.center(
        rx.heading('Productos',align='center'),
        rx.hstack( 
            crear_dialogo_nuevo_producto(),
            justify='center',
            style={'margin-top':'30px'}
        ),
        tabla_productos(CrudState.productos),
        rx.cond(
              CrudState.estatus != "",
              notify_component(CrudState.estatus,'shield-alert','yellow')  
        ),
        direction='column',
        style={"width":"60vw","margin":"auto"}
        )
    )

def tabla_productos(lista_productos: list[Producto])->rx.Component:
    return rx.table.root(
        rx.table.header(
            rx.table.row(
                rx.table.column_header_cell('Clave'),
                rx.table.column_header_cell('Descripción'),
                rx.table.column_header_cell('Existencia'),
                rx.table.column_header_cell('Precio'),
                rx.table.column_header_cell('Acción'),
            )
        ),
        rx.table.body(
            rx.foreach(lista_productos,fila_tabla)
        )
    )

def fila_tabla(producto: Producto) -> rx.Component:
    return rx.table.row(
        rx.table.cell(producto.clave),
        rx.table.cell(producto.descripcion),
        rx.table.cell(producto.existencia),
        rx.table.cell(producto.precio),
        rx.table.cell(rx.hstack(
            crear_dialogo_modificar_producto(producto.clave),
            crear_dialogo_eliminar_producto(producto.id_producto),
        )
       )
    )


#Creación de un cuadro de diálogo
def crear_dialogo_nuevo_producto() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.trigger(rx.button('Crear producto')),
        rx.dialog.content(
            rx.flex(
                rx.dialog.title('Crear producto'),
                formulario_crear_producto(),
                justify='center',
                align='center',
                direction='column',
            ),
            rx.flex(
                rx.dialog.close(rx.button('Cancelar',color_scheme='gray',variant='soft')
                ),
                spacing='3',
                margin_top='16px',
                justify='end',
            ),
            style={'width':'300px'}
        ),
     )

def crear_dialogo_modificar_producto(clave: str) -> rx.Component:
    return rx.dialog.root(
        rx.dialog.trigger(rx.button(rx.icon('pencil'),
                                    on_click=CrudState.get_producto(clave))),
        rx.dialog.content(
            rx.flex(
                rx.dialog.title('Modificar producto'),
                formulario_modificar_producto(),
                justify='center',
                align='center',
                direction='column',
            ),
            rx.flex(
                rx.dialog.close(rx.button('Cancelar',color_scheme='gray',variant='soft')
                ),
                spacing='3',
                margin_top='16px',
                justify='end',
            ),
            style={'width':'300px'}
        ),
     )


def formulario_crear_producto() -> rx.Component:
        return rx.form(
            rx.vstack(
                rx.input(placeholder='Clave',name='clave'),
                rx.input(placeholder='Descripción',name='descripcion'),
                rx.input(placeholder='Existencia',name='existencia'),
                rx.input(placeholder='Precio',name='precio'),
                rx.dialog.close(rx.button('Guardar',type='submit')
            ),
          ),on_submit=CrudState.crear_producto,
        )

def formulario_modificar_producto() -> rx.Component:
        return rx.form(
            rx.vstack(
                rx.input(placeholder='Clave',name='clave_edit',
                         value=CrudState.clave_edit,
                         read_only=True),
                rx.input(placeholder='Descripción',name='descripcion_edit',value=CrudState.descripcion_edit,
                                                  on_change=CrudState.set_descripcion_edit,),
                rx.input(placeholder='Existencia',name='existencia_edit',value=CrudState.existencia_edit,on_change=CrudState.set_existencia_edit,),
                rx.input(placeholder='Precio',name='precio_edit',value=CrudState.precio_edit,on_change=CrudState.set_precio_edit,),
                rx.dialog.close(rx.button('Modificar',type='submit')
            ),
          ),on_submit=CrudState.modificar_producto,
        )

def crear_dialogo_eliminar_producto(id_producto:int) -> rx.Component:
    return rx.dialog.root(
        rx.dialog.trigger(rx.button(rx.icon('trash-2'),color_scheme='red')),
        rx.dialog.content(
            rx.flex(
                rx.dialog.title('Eliminar producto'),
                rx.dialog.description("El producto será eliminado ¿Desea continuar?"),
                justify='center',
                align='center',
                direction='column',
            ),
            rx.flex(
                rx.dialog.close(rx.button('Cancelar',color_scheme='gray',variant='soft')
                ),
                rx.dialog.close(rx.button('Confirmar',
                                          on_click=CrudState.eliminar_producto(id_producto),
                                          color_scheme='gray',variant='soft'),
                ),
                spacing='3',
                margin_top='16px',
                justify='end',
            ),
            style={'width':'300px'}
        ),
     )


app = rx.App()
app.add_page(index)
