create database if not exists learn_fast_api default character set utf8mb4 collate utf8mb4_unicode_ci;

use learn_fast_api;

create table if not exists item
(
    id          int auto_increment comment '物品ID'
        primary key,
    name        varchar(255) not null comment '物品名',
    price       float        not null comment '单价',
    stock       int          not null comment '存量',
    create_time datetime     not null comment '创建时间',
    update_time datetime     not null comment '修改时间'
);

create table if not exists user
(
    id          int auto_increment comment '用户ID'
        primary key,
    username    varchar(255) not null comment '用户名',
    password    varchar(255) not null comment '密码',
    create_time datetime     not null comment '创建时间',
    update_time datetime     not null comment '修改时间'
);
