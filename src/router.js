import { createRouter, createWebHistory } from 'vue-router'
import Login from './components/Login.vue'
import Register from './components/Register.vue'
import Dashboard from './components/Dashboard.vue'
import BaggageList from './components/BaggageList.vue'
import AddBaggage from './components/AddBaggage.vue'
import { useAuth } from './store'

const routes = [
    { 
        path: '/login', 
        component: Login, 
        meta: { guest: true }
    },
    { 
        path: '/register', 
        component: Register, 
        meta: { guest: true }
    },
    { 
        path: '/', 
        component: Dashboard, 
        meta: { requiresAuth: true }
    },
    { 
        path: '/baggage', 
        component: BaggageList, 
        meta: { requiresAuth: true }
    },
    { 
        path: '/add', 
        component: AddBaggage, 
        meta: { requiresAuth: true }
    },
    // Все остальные пути перенаправляем на авторизацию или на главную
    { 
        path: '/:pathMatch(.*)*', 
        redirect: (to) => {
            const { isAuthenticated } = useAuth()
            // Если пользователь авторизован - на главную, иначе на 404
            return isAuthenticated() ? '/' : '/login'
        }
    }
]

const router = createRouter({
    history: createWebHistory(),
    routes,
    scrollBehavior(to, from, savedPosition) {
        return { top: 0 }
    }
})

router.beforeEach((to, from, next) => {
    const { isAuthenticated } = useAuth()
    const authenticated = isAuthenticated()
    
    // Проверка на существование маршрута
    if (to.matched.length === 0) {
        return next(authenticated ? '/' : '/404')
    }
    
    if (to.meta.requiresAuth && !authenticated) {
        next('/login')
    } else if (to.meta.guest && authenticated) {
        next('/')
    } else {
        next()
    }
})

export default router