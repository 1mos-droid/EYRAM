#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

fn main() {
    tauri::Builder::default()
        .setup(|_app| {
            // We removed the intangibility override. 
            // The window is now a physical, clickable app.
            Ok(())
        })
        .run(tauri::generate_context!())
        .expect("error while running EYRAM HUD application");
}
