create database global_superstore;
use global_superstore;

create  table customers(
customer_id varchar(20) Primary Key,
customer_name varchar(100),
segment varchar(50)
) ENGINE = InnoDB;

create table products(
product_key bigint auto_increment primary key,
product_id varchar(30),
product_name varchar(255),
category varchar(100),
sub_category varchar(100),

unique key unique_product(product_id,product_name)
)ENGINE = InnoDB;

create table orders(
row_id INT primary key,
order_id varchar(30),
order_date date,
ship_date date,
ship_mode varchar(50),

customer_id varchar(100),
product_key bigint,

city varchar(100),
state varchar(100),
country varchar(100),
postal_code varchar(100),

market varchar(20),
region varchar(20),

sales decimal(12,2),
quantity int,
discount decimal(5,2),
profit decimal(12,2),
shipping_cost decimal(12,2),
order_priority varchar(30),

constraint fk_customer
	foreign key(customer_id)
	references customers(customer_id),

constraint fk_product
		foreign key(product_key)
        references products(product_key)
)ENGINE = InnoDB;

create index idx_customer on orders(customer_id);
create index idx_product on orders(product_key);
create index idx_order_date on orders(order_date);
create index idx_market on orders(market);