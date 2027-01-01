from typing import Optional
import datetime
import decimal

from sqlalchemy import Boolean, CheckConstraint, Column, Date, ForeignKeyConstraint, Integer, Numeric, PrimaryKeyConstraint, String, Table, Text, UniqueConstraint, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass


class Categories(Base):
    __tablename__ = 'categories'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='categories_pkey'),
        UniqueConstraint('name', name='categories_name_key')
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[Optional[str]] = mapped_column(Text)
    slug: Mapped[Optional[str]] = mapped_column(Text)

    recipes: Mapped[list['Recipes']] = relationship('Recipes', back_populates='category', cascade='all, delete-orphan', passive_deletes=True)


class Ingredients(Base):
    __tablename__ = 'ingredients'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='ingredients_pkey'),
        UniqueConstraint('name', name='ingredients_name_key')
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    calories_per_100g: Mapped[int] = mapped_column(Integer, nullable=False)
    proteins: Mapped[int] = mapped_column(Integer, nullable=False)
    fats: Mapped[int] = mapped_column(Integer, nullable=False)
    carbs: Mapped[int] = mapped_column(Integer, nullable=False)
    name: Mapped[Optional[str]] = mapped_column(Text)

    shopping_list_items: Mapped[list['ShoppingListItems']] = relationship('ShoppingListItems', back_populates='ingredient', cascade='all, delete-orphan', passive_deletes=True)
    recipe_ingredient: Mapped[list['RecipeIngredient']] = relationship('RecipeIngredient', back_populates='ingredient', cascade='all, delete-orphan', passive_deletes=True)


class Permissions(Base):
    __tablename__ = 'permissions'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='permissions_pkey'),
        UniqueConstraint('slug', name='permissions_slug_key')
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    slug: Mapped[Optional[str]] = mapped_column(Text)
    description: Mapped[Optional[str]] = mapped_column(Text)

    role: Mapped[list['Roles']] = relationship('Roles', secondary='role_permissions', back_populates='permission')


class Roles(Base):
    __tablename__ = 'roles'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='roles_pkey'),
        UniqueConstraint('name', name='roles_name_key')
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[Optional[str]] = mapped_column(Text)
    description: Mapped[Optional[str]] = mapped_column(Text)

    permission: Mapped[list['Permissions']] = relationship('Permissions', secondary='role_permissions', back_populates='role')
    user: Mapped[list['User']] = relationship('User', secondary='user_roles', back_populates='role')


class Tags(Base):
    __tablename__ = 'tags'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='tags_pkey'),
        UniqueConstraint('name', name='tags_name_key')
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[Optional[str]] = mapped_column(Text)

    recipe: Mapped[list['Recipes']] = relationship('Recipes', secondary='recipe_tags', back_populates='tag')


class Units(Base):
    __tablename__ = 'units'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='units_pkey'),
        UniqueConstraint('name', name='units_name_key')
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[Optional[str]] = mapped_column(Text)
    grams_equivalent: Mapped[Optional[int]] = mapped_column(Integer)

    shopping_list_items: Mapped[list['ShoppingListItems']] = relationship('ShoppingListItems', back_populates='unit', cascade='all, delete-orphan', passive_deletes=True)
    recipe_ingredient: Mapped[list['RecipeIngredient']] = relationship('RecipeIngredient', back_populates='unit', cascade='all, delete-orphan', passive_deletes=True)


class User(Base):
    __tablename__ = 'user'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='user_pkey'),
        UniqueConstraint('email', name='user_email_key')
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(Text, nullable=False)
    hashed_password: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('true'))

    role: Mapped[list['Roles']] = relationship('Roles', secondary='user_roles', back_populates='user')
    recipes: Mapped[list['Recipes']] = relationship('Recipes', back_populates='author')
    shopping_list_items: Mapped[list['ShoppingListItems']] = relationship('ShoppingListItems', back_populates='user', cascade='all, delete-orphan', passive_deletes=True)
    favorites: Mapped[list['Favorites']] = relationship('Favorites', back_populates='user', cascade='all, delete-orphan', passive_deletes=True)
    reviews: Mapped[list['Reviews']] = relationship('Reviews', back_populates='user', cascade='all, delete-orphan', passive_deletes=True)


class Recipes(Base):
    __tablename__ = 'recipes'
    __table_args__ = (
        CheckConstraint("status = ANY (ARRAY['draft'::text, 'pending'::text, 'published'::text])", name='cheack_status'),
        ForeignKeyConstraint(['author_id'], ['user.id'], name='fk_recipes_author_id'),
        ForeignKeyConstraint(['category_id'], ['categories.id'], ondelete='CASCADE', onupdate='CASCADE', name='fr_recipes_category'),
        PrimaryKeyConstraint('id', name='recipes_pkey')
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    author_id: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(50), nullable=False)
    cooking_time_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    servings: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text('1'))
    status: Mapped[str] = mapped_column(Text, nullable=False, server_default=text("'draft'::text"))
    category_id: Mapped[int] = mapped_column(Integer, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    image_url: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[Optional[datetime.date]] = mapped_column(Date, server_default=text('now()'))

    author: Mapped['User'] = relationship('User', back_populates='recipes')
    category: Mapped['Categories'] = relationship('Categories', back_populates='recipes')
    tag: Mapped[list['Tags']] = relationship('Tags', secondary='recipe_tags', back_populates='recipe')
    favorites: Mapped[list['Favorites']] = relationship('Favorites', back_populates='recipe', cascade='all, delete-orphan', passive_deletes=True)
    recipe_ingredient: Mapped[list['RecipeIngredient']] = relationship('RecipeIngredient', back_populates='recipe', cascade='all, delete-orphan', passive_deletes=True)
    reviews: Mapped[list['Reviews']] = relationship('Reviews', back_populates='recipe', cascade='all, delete-orphan', passive_deletes=True)


t_role_permissions = Table(
    'role_permissions', Base.metadata,
    Column('role_id', Integer, primary_key=True),
    Column('permission_id', Integer, primary_key=True),
    ForeignKeyConstraint(['permission_id'], ['permissions.id'], ondelete='CASCADE', onupdate='CASCADE', name='fk_rolepermissions_permission_id'),
    ForeignKeyConstraint(['role_id'], ['roles.id'], ondelete='CASCADE', onupdate='CASCADE', name='fk_rolepermissions_role_id'),
    PrimaryKeyConstraint('permission_id', 'role_id', name='role_permissions_pkey')
)


class ShoppingListItems(Base):
    __tablename__ = 'shopping_list_items'
    __table_args__ = (
        ForeignKeyConstraint(['ingredient_id'], ['ingredients.id'], ondelete='CASCADE', onupdate='CASCADE', name='fk_shop_ingredients'),
        ForeignKeyConstraint(['unit_id'], ['units.id'], ondelete='CASCADE', onupdate='CASCADE', name='fk_shop_units'),
        ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE', onupdate='CASCADE', name='fk_shop_users'),
        PrimaryKeyConstraint('id', name='shopping_list_items_pkey')
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, nullable=False)
    ingredient_id: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_id: Mapped[int] = mapped_column(Integer, nullable=False)
    amount: Mapped[decimal.Decimal] = mapped_column(Numeric, nullable=False)
    is_bought: Mapped[Optional[bool]] = mapped_column(Boolean, server_default=text('false'))

    ingredient: Mapped['Ingredients'] = relationship('Ingredients', back_populates='shopping_list_items')
    unit: Mapped['Units'] = relationship('Units', back_populates='shopping_list_items')
    user: Mapped['User'] = relationship('User', back_populates='shopping_list_items')


t_user_roles = Table(
    'user_roles', Base.metadata,
    Column('user_id', Integer, primary_key=True),
    Column('role_id', Integer, primary_key=True),
    ForeignKeyConstraint(['role_id'], ['roles.id'], ondelete='CASCADE', onupdate='CASCADE', name='fk_usersroles_role_id'),
    ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE', onupdate='CASCADE', name='fk_usersroles_user_id'),
    PrimaryKeyConstraint('user_id', 'role_id', name='user_roles_pkey')
)


class Favorites(Base):
    __tablename__ = 'favorites'
    __table_args__ = (
        ForeignKeyConstraint(['recipe_id'], ['recipes.id'], ondelete='CASCADE', onupdate='CASCADE', name='fk_favorites_recipe_id'),
        ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE', onupdate='CASCADE', name='fk_favorites_user_id'),
        PrimaryKeyConstraint('recipe_id', 'user_id', name='favorites_pkey')
    )

    recipe_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    added_at: Mapped[datetime.date] = mapped_column(Date, nullable=False, server_default=text('now()'))

    recipe: Mapped['Recipes'] = relationship('Recipes', back_populates='favorites')
    user: Mapped['User'] = relationship('User', back_populates='favorites')


class RecipeIngredient(Base):
    __tablename__ = 'recipe_ingredient'
    __table_args__ = (
        ForeignKeyConstraint(['ingredient_id'], ['ingredients.id'], ondelete='CASCADE', onupdate='CASCADE', name='fk_recipe_ingredients_ingredient_id'),
        ForeignKeyConstraint(['recipe_id'], ['recipes.id'], ondelete='CASCADE', onupdate='CASCADE', name='fk_recipe_ingredients_recipe_id'),
        ForeignKeyConstraint(['unit_id'], ['units.id'], ondelete='CASCADE', onupdate='CASCADE', name='fk_recipe_ingredients_units'),
        PrimaryKeyConstraint('recipe_id', 'ingredient_id', name='recipe_ingredient_pkey')
    )

    recipe_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ingredient_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    amount: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_id: Mapped[int] = mapped_column(Integer, nullable=False)

    ingredient: Mapped['Ingredients'] = relationship('Ingredients', back_populates='recipe_ingredient')
    recipe: Mapped['Recipes'] = relationship('Recipes', back_populates='recipe_ingredient')
    unit: Mapped['Units'] = relationship('Units', back_populates='recipe_ingredient')


t_recipe_tags = Table(
    'recipe_tags', Base.metadata,
    Column('recipe_id', Integer, primary_key=True),
    Column('tag_id', Integer, primary_key=True),
    ForeignKeyConstraint(['recipe_id'], ['recipes.id'], ondelete='CASCADE', onupdate='CASCADE', name='fk_recipetags_recipe_id'),
    ForeignKeyConstraint(['tag_id'], ['tags.id'], ondelete='CASCADE', onupdate='CASCADE', name='fk_recipetags_tag_id'),
    PrimaryKeyConstraint('recipe_id', 'tag_id', name='recipe_tags_pkey')
)


class Reviews(Base):
    __tablename__ = 'reviews'
    __table_args__ = (
        CheckConstraint('rating >= 1 AND rating <= 5', name='chk_rate'),
        ForeignKeyConstraint(['recipe_id'], ['recipes.id'], ondelete='CASCADE', onupdate='CASCADE', name='fk_reviews_recipes'),
        ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE', onupdate='CASCADE', name='fk_reviews_users'),
        PrimaryKeyConstraint('id', name='reviews_pkey')
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, nullable=False)
    recipe_id: Mapped[int] = mapped_column(Integer, nullable=False)
    rating: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text('1'))
    created_at: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    comment: Mapped[Optional[str]] = mapped_column(Text)

    recipe: Mapped['Recipes'] = relationship('Recipes', back_populates='reviews')
    user: Mapped['User'] = relationship('User', back_populates='reviews')
