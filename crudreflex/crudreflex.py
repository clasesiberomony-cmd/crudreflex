import reflex as rx
import asyncio
from util.notify import notify_component 
from modelo.producto import Producto
from modelo.productodao import ProductoDAO

class CrudState(rx.State):
    productos: list[Producto] = []  
    data: dict
    estatus: str = ""

    @rx.event(background=True)
    async def get_all_productos(self): 
        productodao = ProductoDAO()
        lista = productodao.listarProductos()
        productos = []
        for prod in lista:
            productos.append(Producto(id_producto=prod[0],clave=prod[1],descripcion=prod[2],existencia=prod[3],precio=prod[4]))

        async with self:
            self.productos = productos

    
    
    async def handleNotify(self):
        print("Dentro de manejador...")
        async with self:
            await asyncio.sleep(3)
            self.estatus=""
            print("Tiempo de mensaje transcurrido")

    

    @rx.event(background=True)
    async def crear_producto(self, data:dict):
        async with self:
            print('Agregado producto a la BD...')
            print("Datos recibidos:",data)
            productodao = ProductoDAO()
            productodao.producto.clave = data['clave']
            productodao.producto.descripcion = data['descripcion']
            productodao.producto.existencia = data['existencia']
            productodao.producto.precio = data['precio']
            productodao.guardarProducto()            
            self.estatus = "Producto registrado"
        await self.handleNotify()

    @rx.event(background=True)
    async def modificar_producto(self, data:dict):
        async with self:
            print('Modificando producto a la BD...')
            print('Datos recibidos:',data)

            productodao = ProductoDAO()
            productodao.producto.clave = data['clave']
            productodao.producto.descripcion = data['descripcion']
            productodao.producto.existencia = data['existencia']
            productodao.producto.precio = data['precio']
            productodao.actualizarProducto()

            self.estatus = "Producto modificado"
        await self.handleNotify()


    @rx.event(background=True)
    async def eliminar_producto(self, clave: str):
        async with self:
            print('Eliminando producto a la BD...')
            print('Datos recibidos:',clave)
            productodao = ProductoDAO()
            productodao.eliminarProducto()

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
            crear_dialogo_eliminar_producto(producto.clave),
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
        rx.dialog.trigger(rx.button(rx.icon('pencil'))),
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
                rx.input(name='clave',),
                rx.input(name='descripcion'),
                rx.input(name='existencia'),
                rx.input(name='precio'),
                rx.dialog.close(rx.button('Modificar',type='submit')),
          ),on_submit=CrudState.modificar_producto,
        )

def crear_dialogo_eliminar_producto(clave: str) -> rx.Component:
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
                                          on_click=CrudState.eliminar_producto(clave),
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
