import axios from "axios";
import { Notification } from "../types/notification";

const API_BASE_URL = import.meta.env.VITE_API_NOTIFICATION_URL; 

export const notificationService = {
  getNotifications: async (employeeId: string): Promise<Notification[]> => {
    try {
      const res = await axios.get<Notification[]>(`${API_BASE_URL}?employeeId=${employeeId}`);
      return res.data;
    } catch {
      throw new Error("Failed to fetch notifications");
    }
  }
};
