import { NavLink } from 'react-router-dom'
import styles from './Navbar.module.css'

const NAV_ITEMS = [
  { to: '/', label: 'Dashboard', icon: '◧' },
  { to: '/hcp-directory', label: 'HCP Directory', icon: '⚕' },
  { to: '/log-interaction', label: 'Log Interaction', icon: '✎' },
  { to: '/history', label: 'Interaction History', icon: '≣' },
]

export default function Navbar() {
  return (
    <aside className={styles.sidebar}>
      <div className={styles.brand}>
        <div className={styles.brandMark}>RX</div>
        <div>
          <div className={styles.brandName}>AI-First CRM</div>
          <div className={styles.brandSub}>HCP Interaction Suite</div>
        </div>
      </div>

      <nav className={styles.nav}>
        {NAV_ITEMS.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === '/'}
            className={({ isActive }) =>
              isActive ? `${styles.navItem} ${styles.navItemActive}` : styles.navItem
            }
          >
            <span className={styles.navIcon}>{item.icon}</span>
            {item.label}
          </NavLink>
        ))}
      </nav>

      <div className={styles.footer}>
        <div className={styles.footerBadge}>AI Agent: LangGraph + Groq</div>
        <div className={styles.footerModel}>gemma2-9b-it</div>
      </div>
    </aside>
  )
}
